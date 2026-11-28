# Ensayo reproducible de backup y restore sobre PostgreSQL local.
#
# Crea una base fuente con el esquema real de Alembic y datos ficticios,
# genera un dump custom, lo verifica con pg_restore --list, lo restaura en una
# base staging separada y compara tablas, conteos, FKs y revision de Alembic.
# No toca produccion, Neon ni las bases de desarrollo/test.
#
# Uso:
#   powershell -ExecutionPolicy Bypass -File scripts/backup-restore-rehearsal.ps1
#   powershell -ExecutionPolicy Bypass -File scripts/backup-restore-rehearsal.ps1 -CleanupDatabases
#
# Requisitos: PostgreSQL portable en .local/pgsql y apps/api con uv sincronizado.

[CmdletBinding()]
param(
    [string]$SourceDatabase = 'dovexo_rehearsal_src',
    [string]$StagingDatabase = 'dovexo_rehearsal_staging',
    [int]$Port = 55432,
    [string]$AppUser = 'saas',
    [string]$AppPassword = '',
    [string]$AdminUser = 'postgres',
    [string]$AdminPassword = '',
    [switch]$SkipHealthCheck,
    [switch]$CleanupDatabases
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$bin = Join-Path $root '.local\pgsql\bin'
$apiDir = Join-Path $root 'apps\api'
$seedFile = Join-Path $PSScriptRoot 'fixtures\rehearsal_seed.sql'
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$outDir = Join-Path $root ".local\backups\rehearsal\$stamp"

if ([string]::IsNullOrWhiteSpace($AppPassword)) {
    if (-not [string]::IsNullOrWhiteSpace($env:DOVEXO_LOCAL_APP_PASSWORD)) {
        $AppPassword = $env:DOVEXO_LOCAL_APP_PASSWORD
    } else {
        $AppPassword = 'saas_dev_password'
    }
}
if ([string]::IsNullOrWhiteSpace($AdminPassword)) {
    if (-not [string]::IsNullOrWhiteSpace($env:DOVEXO_LOCAL_ADMIN_PASSWORD)) {
        $AdminPassword = $env:DOVEXO_LOCAL_ADMIN_PASSWORD
    } else {
        $AdminPassword = 'postgres_dev_password'
    }
}

# Guardas: este script solo puede crear/borrar bases de ensayo.
$guard = '^dovexo_rehearsal_[a-z0-9_]+$'
if ($SourceDatabase -notmatch $guard -or $StagingDatabase -notmatch $guard) {
    throw "Nombre de base no permitido. Solo se aceptan nombres que cumplan $guard."
}
if ($SourceDatabase -eq $StagingDatabase) {
    throw 'La base fuente y la base staging no pueden ser la misma.'
}
if (-not (Test-Path (Join-Path $bin 'pg_dump.exe'))) {
    throw "PostgreSQL portable no encontrado en $bin. Ejecuta scripts/db-init.ps1."
}
if (-not (Test-Path $seedFile)) {
    throw "No existe el archivo de datos ficticios: $seedFile"
}
if (-not (Test-Path $apiDir)) {
    throw "No existe el directorio de la API: $apiDir"
}

New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function Write-Step {
    param([string]$Message)
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] $Message" -ForegroundColor Cyan
}

function Invoke-PgTool {
    param(
        [Parameter(Mandatory = $true)][string]$Tool,
        [Parameter(Mandatory = $true)][string[]]$Arguments,
        [Parameter(Mandatory = $true)][string]$Password
    )
    $env:PGPASSWORD = $Password
    $path = Join-Path $bin $Tool
    & $path @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Tool fallo con codigo $LASTEXITCODE"
    }
}

function Invoke-PsqlScalar {
    param(
        [Parameter(Mandatory = $true)][string]$Database,
        [Parameter(Mandatory = $true)][string]$Sql
    )
    $env:PGPASSWORD = $AppPassword
    $output = & (Join-Path $bin 'psql.exe') `
        --host=127.0.0.1 --port=$Port --username=$AppUser --dbname=$Database `
        --no-psqlrc --tuples-only --no-align --command=$Sql
    if ($LASTEXITCODE -ne 0) {
        throw "psql fallo con codigo $LASTEXITCODE en $Database"
    }
    return (($output | Out-String).Trim())
}

function Reset-RehearsalDatabase {
    param([Parameter(Mandatory = $true)][string]$Database)
    Invoke-PgTool -Tool 'dropdb.exe' -Password $AdminPassword -Arguments @(
        '--host=127.0.0.1', "--port=$Port", "--username=$AdminUser", '--if-exists', $Database
    )
    Invoke-PgTool -Tool 'createdb.exe' -Password $AdminPassword -Arguments @(
        '--host=127.0.0.1', "--port=$Port", "--username=$AdminUser", '--owner', $AppUser, $Database
    )
}

function Get-TableCounts {
    param([Parameter(Mandatory = $true)][string]$Database)
    $counts = [ordered]@{}
    $tables = Invoke-PsqlScalar -Database $Database `
        -Sql "select table_name from information_schema.tables where table_schema='public' order by 1"
    foreach ($table in ($tables -split "`r?`n" | Where-Object { $_ -ne '' })) {
        if ($table -notmatch '^[a-z0-9_]+$') {
            throw "Nombre de tabla inesperado: $table"
        }
        $counts[$table] = [int64](Invoke-PsqlScalar -Database $Database `
            -Sql "select count(*) from public.$table")
    }
    return $counts
}

$report = New-Object System.Collections.Generic.List[string]
$report.Add('# Ensayo local de backup y restore')
$report.Add('')
$report.Add("- Fecha: $(Get-Date -Format o)")
$report.Add("- Host: 127.0.0.1:$Port")
$report.Add("- Base fuente: $SourceDatabase")
$report.Add("- Base staging: $StagingDatabase")
$report.Add('- Datos: ficticios, cargados desde scripts/fixtures/rehearsal_seed.sql')
$report.Add('- Produccion/Neon: no involucrados')
$report.Add('')

try {
    Write-Step "1/9 Recreando base fuente $SourceDatabase"
    Reset-RehearsalDatabase -Database $SourceDatabase

    Write-Step '2/9 Aplicando migraciones Alembic hasta head'
    $env:DATABASE_URL_SYNC = "postgresql+psycopg://$AppUser`:$AppPassword@127.0.0.1`:$Port/$SourceDatabase"
    Push-Location $apiDir
    try {
        & uv run alembic upgrade head
        if ($LASTEXITCODE -ne 0) {
            throw "alembic upgrade head fallo con codigo $LASTEXITCODE"
        }
    } finally {
        Pop-Location
        Remove-Item Env:\DATABASE_URL_SYNC -ErrorAction SilentlyContinue
    }

    $sourceHead = Invoke-PsqlScalar -Database $SourceDatabase -Sql 'select version_num from alembic_version'
    Write-Host "Revision Alembic en fuente: $sourceHead"
    $report.Add("- Revision Alembic: $sourceHead")

    Write-Step '3/9 Cargando datos ficticios'
    $env:PGPASSWORD = $AppPassword
    & (Join-Path $bin 'psql.exe') `
        --host=127.0.0.1 --port=$Port --username=$AppUser --dbname=$SourceDatabase `
        --no-psqlrc --set=ON_ERROR_STOP=1 --file=$seedFile
    if ($LASTEXITCODE -ne 0) {
        throw "La carga de datos ficticios fallo con codigo $LASTEXITCODE"
    }

    $sourceTables = Invoke-PsqlScalar -Database $SourceDatabase `
        -Sql "select count(*) from information_schema.tables where table_schema='public'"
    $sourceRows = Invoke-PsqlScalar -Database $SourceDatabase -Sql @'
select coalesce(sum(c), 0) from (
  select count(*) as c from tenants
  union all select count(*) from users
  union all select count(*) from customers
  union all select count(*) from service_requests
  union all select count(*) from work_orders
  union all select count(*) from quotes
  union all select count(*) from quote_items
  union all select count(*) from payments
  union all select count(*) from appointments
) t
'@
    Write-Host "Fuente: $sourceTables tablas, $sourceRows filas en tablas de negocio"
    $report.Add("- Fuente: $sourceTables tablas, $sourceRows filas de negocio")

    Write-Step '4/9 Generando dump custom y SHA-256'
    $dumpName = "dovexo_rehearsal_$stamp.dump"
    $dumpPath = Join-Path $outDir $dumpName
    Invoke-PgTool -Tool 'pg_dump.exe' -Password $AppPassword -Arguments @(
        '--host=127.0.0.1', "--port=$Port", "--username=$AppUser", "--dbname=$SourceDatabase",
        '--format=custom', '--no-owner', '--no-privileges', "--file=$dumpPath"
    )
    $dumpSize = (Get-Item $dumpPath).Length
    $sha = (Get-FileHash -Path $dumpPath -Algorithm SHA256).Hash.ToLowerInvariant()
    $shaFile = Join-Path $outDir "$dumpName.sha256"
    Set-Content -Path $shaFile -Value "$sha  $dumpName" -Encoding ASCII
    Write-Host "Dump: $dumpName ($dumpSize bytes)"
    Write-Host "SHA-256: $sha"
    $report.Add("- Dump: $dumpName")
    $report.Add("- Tamano: $dumpSize bytes")
    $report.Add("- SHA-256: $sha")

    Write-Step '5/9 Verificando legibilidad con pg_restore --list'
    $listFile = Join-Path $outDir "$dumpName.toc.txt"
    $env:PGPASSWORD = $AppPassword
    & (Join-Path $bin 'pg_restore.exe') --list $dumpPath > $listFile
    if ($LASTEXITCODE -ne 0) {
        throw "pg_restore --list fallo con codigo $LASTEXITCODE"
    }
    $tocEntries = (Get-Content $listFile | Where-Object { $_ -match '^\d+;' }).Count
    if ($tocEntries -eq 0) {
        throw 'pg_restore --list no devolvio entradas; el dump estaria vacio o corrupto.'
    }
    Write-Host "TOC: $tocEntries entradas"
    $report.Add("- TOC: $tocEntries entradas")

    Write-Step '6/9 Recreando base staging y restaurando'
    Reset-RehearsalDatabase -Database $StagingDatabase
    Invoke-PgTool -Tool 'pg_restore.exe' -Password $AppPassword -Arguments @(
        '--host=127.0.0.1', "--port=$Port", "--username=$AppUser", "--dbname=$StagingDatabase",
        '--no-owner', '--no-privileges', $dumpPath
    )

    Write-Step '7/9 Comparando revision Alembic, tablas, conteos y FKs'
    $stagingHead = Invoke-PsqlScalar -Database $StagingDatabase -Sql 'select version_num from alembic_version'
    if ($stagingHead -ne $sourceHead) {
        throw "Revision Alembic distinta: fuente=$sourceHead staging=$stagingHead"
    }

    $sourceCounts = Get-TableCounts -Database $SourceDatabase
    $stagingCounts = Get-TableCounts -Database $StagingDatabase
    $countRows = New-Object System.Collections.Generic.List[string]
    $countRows.Add('')
    $countRows.Add('| Tabla | Fuente | Staging | Estado |')
    $countRows.Add('| --- | ---: | ---: | --- |')
    $mismatches = @()
    foreach ($table in $sourceCounts.Keys) {
        if (-not $stagingCounts.Contains($table)) {
            $mismatches += "falta la tabla $table en staging"
            $countRows.Add("| $table | $($sourceCounts[$table]) | - | FALLA |")
            continue
        }
        $sourceCount = $sourceCounts[$table]
        $stagingCount = $stagingCounts[$table]
        $state = if ($sourceCount -eq $stagingCount) { 'OK' } else { 'FALLA' }
        if ($state -eq 'FALLA') {
            $mismatches += "conteo distinto en $table ($sourceCount vs $stagingCount)"
        }
        $countRows.Add("| $table | $sourceCount | $stagingCount | $state |")
    }
    if ($stagingCounts.Count -ne $sourceCounts.Count) {
        $mismatches += "cantidad de tablas distinta ($($sourceCounts.Count) vs $($stagingCounts.Count))"
    }
    if ($mismatches.Count -gt 0) {
        throw ("Verificacion de conteos fallo: " + ($mismatches -join '; '))
    }
    $report.Add("- Tablas comparadas: $($sourceCounts.Count)")
    $report.Add("- Conteos por tabla: coinciden")
    $report.AddRange($countRows)

    $fkTotal = Invoke-PsqlScalar -Database $StagingDatabase `
        -Sql "select count(*) from pg_constraint where contype='f' and connamespace='public'::regnamespace"
    $fkNotValid = Invoke-PsqlScalar -Database $StagingDatabase `
        -Sql "select count(*) from pg_constraint where contype='f' and connamespace='public'::regnamespace and not convalidated"
    if ([int]$fkNotValid -ne 0) {
        throw "Hay $fkNotValid FKs no validadas en staging"
    }
    Write-Host "FKs en staging: $fkTotal (0 no validadas)"
    $report.Add("- Foreign keys: $fkTotal, no validadas: $fkNotValid")

    $tenantSplit = Invoke-PsqlScalar -Database $StagingDatabase `
        -Sql "select string_agg(slug || '=' || total, ', ' order by slug) from (select t.slug, count(c.id) as total from tenants t left join customers c on c.tenant_id = t.id group by t.slug) x"
    Write-Host "Clientes por tenant en staging: $tenantSplit"
    $report.Add("- Clientes por tenant: $tenantSplit")

    Write-Step '8/9 Smoke test de health/ready contra la base restaurada'
    if ($SkipHealthCheck) {
        Write-Host 'Health check omitido por -SkipHealthCheck.'
        $report.Add('- Health ready: omitido')
    } else {
        $probeFile = Join-Path $outDir 'health_probe.py'
        $probe = @'
import asyncio
import logging
import sys

from httpx import ASGITransport, AsyncClient

logging.getLogger("httpx").setLevel(logging.WARNING)

from app.main import app


async def main() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://rehearsal") as client:
        response = await client.get("/api/v1/health/ready")
        print(f"health_ready={response.status_code} body={response.text}")
        sys.exit(0 if response.status_code == 200 else 1)


asyncio.run(main())
'@
        Set-Content -Path $probeFile -Value $probe -Encoding UTF8
        $env:DATABASE_URL = "postgresql+asyncpg://$AppUser`:$AppPassword@127.0.0.1`:$Port/$StagingDatabase"
        $env:DATABASE_URL_SYNC = "postgresql+psycopg://$AppUser`:$AppPassword@127.0.0.1`:$Port/$StagingDatabase"
        $env:APP_ENV = 'test'
        $env:RATE_LIMIT_ENABLED = 'false'
        $env:ALLOWED_HOSTS = '["*"]'
        $env:PYTHONPATH = $apiDir
        $previousEap = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        Push-Location $apiDir
        try {
            $healthOutput = & uv run python $probeFile 2>&1
            $healthExit = $LASTEXITCODE
        } finally {
            Pop-Location
            Remove-Item Env:\DATABASE_URL -ErrorAction SilentlyContinue
            Remove-Item Env:\DATABASE_URL_SYNC -ErrorAction SilentlyContinue
            Remove-Item Env:\APP_ENV -ErrorAction SilentlyContinue
            Remove-Item Env:\RATE_LIMIT_ENABLED -ErrorAction SilentlyContinue
            Remove-Item Env:\ALLOWED_HOSTS -ErrorAction SilentlyContinue
            Remove-Item Env:\PYTHONPATH -ErrorAction SilentlyContinue
            $ErrorActionPreference = $previousEap
        }
        $healthText = ($healthOutput | Out-String).Trim()
        Write-Host $healthText
        $report.Add("- Health ready: $healthText")
        if ($healthExit -ne 0) {
            throw "health/ready fallo con codigo $healthExit"
        }
    }

    Write-Step '9/9 Escribiendo reporte'
    $report.Add('')
    $report.Add('## Resultado')
    $report.Add('')
    $report.Add('**PASS**: dump generado, verificado, restaurado y comparable con la fuente.')
    $report.Add('')
    $report.Add('Este ensayo valida el procedimiento y el esquema, no un backup real de Neon.')
    $report.Add('')
    $report.Add("- Archivos: $outDir")
    $reportPath = Join-Path $outDir 'report.md'
    Set-Content -Path $reportPath -Value $report -Encoding UTF8

    Write-Host ''
    Write-Host 'ENSAYO COMPLETADO' -ForegroundColor Green
    Write-Host "Dump:    $dumpPath"
    Write-Host "Reporte: $reportPath"
    Write-Host "Bases:   $SourceDatabase (fuente), $StagingDatabase (staging)"

    if ($CleanupDatabases) {
        Write-Step 'Limpiando bases de ensayo (-CleanupDatabases)'
        Invoke-PgTool -Tool 'dropdb.exe' -Password $AdminPassword -Arguments @(
            '--host=127.0.0.1', "--port=$Port", "--username=$AdminUser", '--if-exists', $StagingDatabase
        )
        Invoke-PgTool -Tool 'dropdb.exe' -Password $AdminPassword -Arguments @(
            '--host=127.0.0.1', "--port=$Port", "--username=$AdminUser", '--if-exists', $SourceDatabase
        )
        Write-Host 'Bases de ensayo eliminadas. El dump y el reporte se conservan en .local/backups/rehearsal.'
    }
} catch {
    $report.Add('')
    $report.Add('## Resultado')
    $report.Add('')
    $report.Add("**FAIL**: $($_.Exception.Message)")
    $reportPath = Join-Path $outDir 'report.md'
    Set-Content -Path $reportPath -Value $report -Encoding UTF8
    Write-Error $_
    exit 1
}
