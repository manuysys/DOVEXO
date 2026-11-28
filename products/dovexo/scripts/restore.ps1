# Restores a custom-format backup into a local PostgreSQL database.
# ADVERTENCIA: por defecto usa --clean --if-exists y borra objetos del destino.
# Usar -NoClean solo contra una base vacia. No apuntar a produccion.
param(
    [Parameter(Mandatory = $true)]
    [string]$BackupFile,
    [string]$Database = 'saas_gestion_dev',
    [string]$User = 'saas',
    [string]$Password = '',
    [int]$Port = 55432,
    [switch]$NoClean
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($Password)) {
    if (-not [string]::IsNullOrWhiteSpace($env:DOVEXO_LOCAL_APP_PASSWORD)) {
        $Password = $env:DOVEXO_LOCAL_APP_PASSWORD
    } else {
        $Password = 'saas_dev_password'
    }
}

if (-not (Test-Path -LiteralPath $BackupFile)) {
    throw "No existe el backup: $BackupFile"
}
$backupPath = (Resolve-Path -LiteralPath $BackupFile).Path
if ((Get-Item -LiteralPath $backupPath).Length -eq 0) {
    throw "El backup esta vacio: $backupPath"
}
if ($Database -match '^(postgres|template[0-9]+)$') {
    throw "Base destino no permitida: $Database"
}

$root = Split-Path -Parent $PSScriptRoot
$bin = Join-Path $root '.local\pgsql\bin'
$env:PGPASSWORD = $Password

Write-Host 'Verificando que el dump sea legible...'
& (Join-Path $bin 'pg_restore.exe') --list $backupPath > $null
if ($LASTEXITCODE -ne 0) {
    throw "pg_restore --list fallo con codigo $LASTEXITCODE; el dump no es legible."
}

if ($NoClean) {
    Write-Host "Restaurando sin --clean en $Database..."
    $restoreArgs = @(
        '--host=127.0.0.1',
        "--port=$Port",
        "--username=$User",
        "--dbname=$Database",
        '--no-owner',
        '--no-privileges',
        $backupPath
    )
} else {
    Write-Host "Restaurando con --clean --if-exists en $Database (destructivo)..."
    $restoreArgs = @(
        '--host=127.0.0.1',
        "--port=$Port",
        "--username=$User",
        "--dbname=$Database",
        '--clean',
        '--if-exists',
        '--no-owner',
        '--no-privileges',
        $backupPath
    )
}

& (Join-Path $bin 'pg_restore.exe') @restoreArgs
if ($LASTEXITCODE -ne 0) {
    throw "pg_restore fallo con codigo $LASTEXITCODE"
}

Write-Host "Backup restaurado en $Database"
