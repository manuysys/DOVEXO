# Verifica un dump custom y lo restaura en una base staging local.
#
# Pensado para un dump real descargado del artifact de GitHub o del bucket,
# o para el dump generado por backup.ps1. No toca produccion ni Neon.
#
# Uso tipico:
#   powershell -ExecutionPolicy Bypass -File scripts/verify-restore.ps1 `
#     -BackupFile .local/backups/dovexo-20261128.dump `
#     -StagingDatabase dovexo_staging_verify -Reset
#
# La base destino debe empezar con dovexo_staging_ o dovexo_rehearsal_.
# Con -Reset se borra y recrea; sin -Reset debe existir y estar vacia.

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$BackupFile,
    [string]$StagingDatabase = 'dovexo_staging_verify',
    [int]$Port = 55432,
    [string]$AppUser = 'saas',
    [string]$AppPassword = '',
    [string]$AdminUser = 'postgres',
    [string]$AdminPassword = '',
    [string]$ExpectedSha256 = '',
    [switch]$Reset,
    [switch]$HealthCheck
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$bin = Join-Path $root '.local\pgsql\bin'
$apiDir = Join-Path $root 'apps\api'
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$outDir = Join-Path $root ".local\backups\verify\$stamp"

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

if ($StagingDatabase -notmatch '^dovexo_(staging|rehearsal)_[a-z0-9_]+$') {
    throw 'La base destino debe empezar con dovexo_staging_ o dovexo_rehearsal_.'
}
if (-not (Test-Path -LiteralPath $BackupFile)) {
    throw "No existe el dump: $BackupFile"
}
$backupPath = (Resolve-Path -LiteralPath $BackupFile).Path
if ((Get-Item -LiteralPath $backupPath).Length -eq 0) {
    throw "El dump esta vacio: $backupPath"
}
if (-not (Test-Path (Join-Path $bin 'pg_restore.exe'))) {
    throw "PostgreSQL portable no encontrado en $bin. Ejecuta scripts/db-init.ps1."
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
    & (Join-Path $bin $Tool) @Arguments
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

$report = New-Object System.Collections.Generic.List[string]
$report.Add('# Verificacion de restore en staging local')
$report.Add('')
$report.Add("- Fecha: $(Get-Date -Format o)")
$report.Add("- Dump: $backupPath")
$report.Add("- Base destino: $StagingDatabase en 127.0.0.1:$Port")
$report.Add('- Produccion/Neon: no involucrados')
$report.Add('')

try {
    Write-Step '1/6 Verificando tamano y SHA-256'
    $size = (Get-Item -LiteralPath $backupPath).Length
    $sha = (Get-FileHash -LiteralPath $backupPath -Algorithm SHA256).Hash.ToLowerInvariant()
    if (-not [string]::IsNullOrWhiteSpace($ExpectedSha256)) {
        $expected = $ExpectedSha256.Trim().ToLowerInvariant()
        if ($sha -ne $expected) {
            throw "SHA-256 no coincide. Esperado=$expected obtenido=$sha"
        }
        Write-Host 'SHA-256 coincide con el valor esperado.'
    }
    Write-Host "Dump: $size bytes, SHA-256 $sha"
    $report.Add("- Tamano: $size bytes")
    $report.Add("- SHA-256: $sha")

    Write-Step '2/6 Verificando que pg_restore pueda leer el dump'
    $listFile = Join-Path $outDir 'restore-list.txt'
    $env:PGPASSWORD = $AppPassword
    & (Join-Path $bin 'pg_restore.exe') --list $backupPath > $listFile
    if ($LASTEXITCODE -ne 0) {
        throw "pg_restore --list fallo con codigo $LASTEXITCODE"
    }
    $tocEntries = (Get-Content -LiteralPath $listFile | Where-Object { $_ -match '^\d+;' }).Count
    if ($tocEntries -eq 0) {
        throw 'El dump no tiene entradas legibles.'
    }
    Write-Host "TOC: $tocEntries entradas"
    $report.Add("- TOC: $tocEntries entradas")

    Write-Step "3/6 Preparando base destino $StagingDatabase"
    if ($Reset) {
        Invoke-PgTool -Tool 'dropdb.exe' -Password $AdminPassword -Arguments @(
            '--host=127.0.0.1', "--port=$Port", "--username=$AdminUser", '--if-exists', $StagingDatabase
        )
        Invoke-PgTool -Tool 'createdb.exe' -Password $AdminPassword -Arguments @(
            '--host=127.0.0.1', "--port=$Port", "--username=$AdminUser", '--owner', $AppUser, $StagingDatabase
        )
    } else {
        $existingTables = Invoke-PsqlScalar -Database $StagingDatabase `
            -Sql "select count(*) from information_schema.tables where table_schema='public'"
        if ([int]$existingTables -ne 0) {
            throw "La base $StagingDatabase ya tiene $existingTables tablas. Usa -Reset o una base vacia."
        }
    }

    Write-Step '4/6 Restaurando dump'
    Invoke-PgTool -Tool 'pg_restore.exe' -Password $AppPassword -Arguments @(
        '--host=127.0.0.1', "--port=$Port", "--username=$AppUser", "--dbname=$StagingDatabase",
        '--no-owner', '--no-privileges', $backupPath
    )

    Write-Step '5/6 Verificando esquema, FKs y revision Alembic'
    $tableCount = Invoke-PsqlScalar -Database $StagingDatabase `
        -Sql "select count(*) from information_schema.tables where table_schema='public'"
    if ([int]$tableCount -eq 0) {
        throw 'La restauracion no creo tablas en public.'
    }
    $head = Invoke-PsqlScalar -Database $StagingDatabase -Sql 'select version_num from alembic_version'
    if ([string]::IsNullOrWhiteSpace($head)) {
        throw 'No se pudo leer alembic_version en la base restaurada.'
    }
    $fkTotal = Invoke-PsqlScalar -Database $StagingDatabase `
        -Sql "select count(*) from pg_constraint where contype='f' and connamespace='public'::regnamespace"
    $fkNotValid = Invoke-PsqlScalar -Database $StagingDatabase `
        -Sql "select count(*) from pg_constraint where contype='f' and connamespace='public'::regnamespace and not convalidated"
    if ([int]$fkNotValid -ne 0) {
        throw "Hay $fkNotValid FKs no validadas."
    }

    Write-Host "Tablas: $tableCount, Alembic: $head, FKs: $fkTotal (0 no validadas)"
    $report.Add("- Tablas: $tableCount")
    $report.Add("- Alembic: $head")
    $report.Add("- FKs: $fkTotal, no validadas: $fkNotValid")

    $report.Add('')
    $report.Add('| Tabla | Filas |')
    $report.Add('| --- | ---: |')
    foreach ($table in @('tenants', 'users', 'customers', 'service_requests', 'work_orders', 'quotes', 'quote_items', 'payments', 'appointments')) {
        $exists = Invoke-PsqlScalar -Database $StagingDatabase `
            -Sql "select count(*) from information_schema.tables where table_schema='public' and table_name='$table'"
        if ([int]$exists -eq 1) {
            $rows = Invoke-PsqlScalar -Database $StagingDatabase -Sql "select count(*) from public.$table"
            Write-Host "  $table = $rows"
            $report.Add("| $table | $rows |")
        }
    }

    Write-Step '6/6 Smoke test opcional'
    if (-not $HealthCheck) {
        Write-Host 'Health check omitido (usar -HealthCheck para ejecutarlo).'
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
    async with AsyncClient(transport=transport, base_url="http://verify") as client:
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

    $report.Add('')
    $report.Add('## Resultado')
    $report.Add('')
    $report.Add('**PASS**: el dump se pudo leer y restaurar; esquema, FKs y Alembic verificados.')
    $reportPath = Join-Path $outDir 'report.md'
    Set-Content -Path $reportPath -Value $report -Encoding UTF8

    Write-Host ''
    Write-Host 'RESTORE VERIFICADO' -ForegroundColor Green
    Write-Host "Base:    $StagingDatabase"
    Write-Host "Reporte: $reportPath"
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
