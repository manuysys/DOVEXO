# Prepares the local staging database used by the E2E run:
#   * starts the portable PostgreSQL cluster when it is not running;
#   * creates the staging database when it does not exist (idempotent);
#   * runs `alembic upgrade head` against that database only.
#
# It does not start API/web servers, does not open HTTP ports, does not touch
# production and does not read any production .env. Every DATABASE_URL set here
# is process scoped: nothing is written to disk and credentials are never
# printed in clear text.
param(
    [ValidatePattern('^saas_gestion_e2e[a-z0-9_]*$')]
    [string]$Database = 'saas_gestion_e2e'
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$local = Join-Path $root '.local'
$bin = Join-Path $local 'pgsql\bin'
$data = Join-Path $local 'pgdata'
$log = Join-Path $data 'postgres.log'
$api = Join-Path $root 'apps\api'
$web = Join-Path $root 'apps\web'

$pgHost = '127.0.0.1'
$pgPort = 55432
# Credenciales del cluster portable local. No son secretos de produccion: son
# las mismas que publica scripts/db-init.ps1 al inicializar el cluster. Este
# script no las imprime: la salida usa `***` o el placeholder <password-local>.
$appUser = 'saas'
$appPassword = 'saas_dev_password'
$superUser = 'postgres'
$passwordPlaceholder = '<password-local>'

$databaseUrl = "postgresql+asyncpg://${appUser}:${appPassword}@${pgHost}:${pgPort}/${Database}"
$databaseUrlSync = "postgresql+psycopg://${appUser}:${appPassword}@${pgHost}:${pgPort}/${Database}"

function Write-Step([string]$Text) {
    Write-Host ''
    Write-Host "== $Text"
}

function Format-Url([string]$Url, [string]$Mask = '***') {
    return ($Url -replace '(://[^:]+:)[^@]+(@)', ('${1}' + $Mask + '${2}'))
}

# Las variables de entorno se restauran en el finally: el script no deja
# PGPASSWORD ni URLs de staging en el entorno del proceso.
$hadPgPassword = Test-Path Env:\PGPASSWORD
if ($hadPgPassword) { $previousPgPassword = $env:PGPASSWORD }
$hadDatabaseUrl = Test-Path Env:\DATABASE_URL
if ($hadDatabaseUrl) { $previousDatabaseUrl = $env:DATABASE_URL }
$hadDatabaseUrlSync = Test-Path Env:\DATABASE_URL_SYNC
if ($hadDatabaseUrlSync) { $previousDatabaseUrlSync = $env:DATABASE_URL_SYNC }

Write-Host 'DOVEXO - staging local'
Write-Host "Base objetivo: $Database"
Write-Host "Cluster: $pgHost`:$pgPort (PostgreSQL portable; no es Neon ni produccion)"

try {
    # Las utilidades nativas (psql, uv) escriben progreso en stderr. Con
    # ErrorActionPreference=Stop eso abortaria el script cuando la salida se
    # redirige; los fallos reales se detectan con $LASTEXITCODE y throw.
    $ErrorActionPreference = 'Continue'

    # --- 0. Requisitos -------------------------------------------------------
    if (-not (Test-Path (Join-Path $bin 'pg_ctl.exe'))) {
        throw "PostgreSQL portable no encontrado en $bin. Ejecuta scripts/db-init.ps1 antes de este script."
    }
    if (-not (Test-Path (Join-Path $data 'PG_VERSION'))) {
        throw "Data directory no encontrado en $data. Ejecuta scripts/db-init.ps1 antes de este script."
    }
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
        throw 'uv no encontrado en PATH. Sin uv no se pueden aplicar las migraciones de apps/api.'
    }
    if (-not (Test-Path (Join-Path $api 'pyproject.toml'))) {
        throw "apps/api no encontrado en $api."
    }

    # --- 1. PostgreSQL portable ----------------------------------------------
    Write-Step '1/4 PostgreSQL'
    & (Join-Path $bin 'pg_isready.exe') -h $pgHost -p $pgPort *> $null
    if ($LASTEXITCODE -ne 0) {
        Write-Host 'No responde. Iniciando con scripts/db-start.ps1...'
        # Se invoca en un proceso hijo porque db-start.ps1 usa `exit`, que
        # terminaria este script si se llamara en el mismo proceso.
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'db-start.ps1')
        if ($LASTEXITCODE -ne 0) {
            throw "No se pudo iniciar PostgreSQL portable. Revisa $log"
        }
        & (Join-Path $bin 'pg_isready.exe') -h $pgHost -p $pgPort *> $null
        if ($LASTEXITCODE -ne 0) {
            throw "PostgreSQL no responde en $pgHost`:$pgPort despues de iniciarlo. Revisa $log"
        }
    } else {
        Write-Host "PostgreSQL ya esta en ejecucion en $pgHost`:$pgPort"
    }

    $env:PGPASSWORD = $appPassword

    # --- 2. Base de datos (idempotente) --------------------------------------
    Write-Step '2/4 Base de datos'
    $exists = & (Join-Path $bin 'psql.exe') -h $pgHost -p $pgPort -U $appUser -d postgres `
        -tAc "SELECT 1 FROM pg_database WHERE datname='$Database'"
    if ($LASTEXITCODE -ne 0) {
        throw "No se pudo consultar el cluster con el usuario local '$appUser'. Ejecuta scripts/db-init.ps1 para crear el rol y las bases locales."
    }
    $existsText = ($exists | Out-String).Trim()

    if ($existsText -eq '1') {
        Write-Host "Base existente: $Database (no se modifica su contenido mas alla de las migraciones)"
    } else {
        $pgpass = Join-Path $local 'pgpass.txt'
        if (-not (Test-Path $pgpass)) {
            throw "La base $Database no existe y falta $pgpass para crearla con el superusuario local. Ejecuta scripts/db-init.ps1."
        }
        Write-Host "Creando base $Database (owner: $appUser)..."
        $previousPassword = $env:PGPASSWORD
        $env:PGPASSWORD = (Get-Content $pgpass -Raw).Trim()
        try {
            & (Join-Path $bin 'createdb.exe') -h $pgHost -p $pgPort -U $superUser -O $appUser $Database
            if ($LASTEXITCODE -ne 0) {
                throw "No se pudo crear la base $Database. Revisa que el cluster local permita el usuario $superUser."
            }
        } finally {
            $env:PGPASSWORD = $previousPassword
        }
        Write-Host "Base creada: $Database"
    }

    $current = & (Join-Path $bin 'psql.exe') -h $pgHost -p $pgPort -U $appUser -d $Database `
        -tAc 'SELECT current_database()'
    if ($LASTEXITCODE -ne 0) {
        throw "La base $Database no acepta conexiones con el usuario local '$appUser'."
    }
    $currentText = ($current | Out-String).Trim()
    if ($currentText -ne $Database) {
        throw "Conexion inesperada: se esperaba la base $Database y se obtuvo '$currentText'."
    }

    # --- 3. Migraciones ------------------------------------------------------
    Write-Step '3/4 Migraciones (solo esta base)'
    # Las variables de entorno tienen prioridad sobre .env en pydantic-settings,
    # asi que el proceso hijo de alembic apunta a staging aunque exista otro
    # .env local.
    $env:DATABASE_URL = $databaseUrl
    $env:DATABASE_URL_SYNC = $databaseUrlSync
    Write-Host "DATABASE_URL      = $(Format-Url $databaseUrl)"
    Write-Host "DATABASE_URL_SYNC = $(Format-Url $databaseUrlSync)"

    Push-Location $api
    try {
        uv run alembic upgrade head
        if ($LASTEXITCODE -ne 0) {
            throw "alembic upgrade head fallo con codigo $LASTEXITCODE sobre $Database."
        }
    } finally {
        Pop-Location
    }

    # --- 4. Estado -----------------------------------------------------------
    Write-Step '4/4 Estado'
    $revision = & (Join-Path $bin 'psql.exe') -h $pgHost -p $pgPort -U $appUser -d $Database `
        -tAc 'SELECT version_num FROM alembic_version'
    $revisionText = ($revision | Out-String).Trim()
    $tables = & (Join-Path $bin 'psql.exe') -h $pgHost -p $pgPort -U $appUser -d $Database `
        -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema='public'"
    $tablesText = ($tables | Out-String).Trim()

    Write-Host "Base:             $Database"
    Write-Host "Revision Alembic: $revisionText"
    Write-Host "Tablas (public):  $tablesText"
    Write-Host 'PostgreSQL:       en ejecucion (no lo detiene este script)'
    Write-Host 'API/web:          detenidos (este script no arranca servidores)'

    Write-Host ''
    Write-Host 'Siguiente paso, en dos terminales (la API debe apuntar a esta base):'
    Write-Host ''
    Write-Host "  cd `"$api`""
    Write-Host "  `$env:DATABASE_URL = '$(Format-Url $databaseUrl $passwordPlaceholder)'"
    Write-Host "  `$env:DATABASE_URL_SYNC = '$(Format-Url $databaseUrlSync $passwordPlaceholder)'"
    Write-Host '  uv run uvicorn app.main:app --reload --port 8000'
    Write-Host ''
    Write-Host "  cd `"$web`""
    Write-Host '  pnpm dev'
    Write-Host ''
    Write-Host 'Web: http://localhost:3000   API: http://localhost:8000/docs'
    Write-Host "Reemplaza $passwordPlaceholder por la clave local del cluster portable"
    Write-Host '(la imprime scripts/db-init.ps1 al inicializarlo). Es una credencial'
    Write-Host 'local: no sirve contra Neon ni produccion.'
    Write-Host 'Detalle, reset y advertencias: products/dovexo/docs/LOCAL_STAGING.md'
} finally {
    # No dejar credenciales ni URLs de staging en el entorno del proceso.
    if ($hadPgPassword) { $env:PGPASSWORD = $previousPgPassword }
    else { Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue }
    if ($hadDatabaseUrl) { $env:DATABASE_URL = $previousDatabaseUrl }
    else { Remove-Item Env:\DATABASE_URL -ErrorAction SilentlyContinue }
    if ($hadDatabaseUrlSync) { $env:DATABASE_URL_SYNC = $previousDatabaseUrlSync }
    else { Remove-Item Env:\DATABASE_URL_SYNC -ErrorAction SilentlyContinue }
}
