# Creates a verified custom-format backup of the local PostgreSQL database.
param(
    [string]$Database = 'saas_gestion_dev',
    [string]$User = 'saas',
    [string]$Password = '',
    [int]$Port = 55432,
    [string]$BackupDir = ''
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($Password)) {
    if (-not [string]::IsNullOrWhiteSpace($env:DOVEXO_LOCAL_APP_PASSWORD)) {
        $Password = $env:DOVEXO_LOCAL_APP_PASSWORD
    } else {
        $Password = 'saas_dev_password'
    }
}

$root = Split-Path -Parent $PSScriptRoot
$bin = Join-Path $root '.local\pgsql\bin'
if ([string]::IsNullOrWhiteSpace($BackupDir)) {
    $BackupDir = Join-Path $root '.local\backups'
}
New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null

if (-not (Test-Path (Join-Path $bin 'pg_dump.exe'))) {
    throw "PostgreSQL portable no encontrado en $bin. Ejecuta scripts/db-init.ps1."
}

$timestamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$out = Join-Path $BackupDir "saas_gestion_$timestamp.dump"
$env:PGPASSWORD = $Password

Write-Host "Generando dump de $Database en 127.0.0.1:$Port..."
& (Join-Path $bin 'pg_dump.exe') `
    --host=127.0.0.1 `
    --port=$Port `
    --username=$User `
    --dbname=$Database `
    --format=custom `
    --no-owner `
    --no-privileges `
    --file=$out

if ($LASTEXITCODE -ne 0) {
    throw "pg_dump fallo con codigo $LASTEXITCODE"
}
if (-not (Test-Path $out) -or (Get-Item $out).Length -eq 0) {
    throw "El dump quedo vacio: $out"
}

Write-Host 'Verificando legibilidad con pg_restore --list...'
& (Join-Path $bin 'pg_restore.exe') --list $out > $null
if ($LASTEXITCODE -ne 0) {
    throw "pg_restore --list fallo con codigo $LASTEXITCODE; el dump no es legible."
}

$sha = (Get-FileHash -Path $out -Algorithm SHA256).Hash.ToLowerInvariant()
$shaFile = "$out.sha256"
Set-Content -Path $shaFile -Value "$sha  $((Split-Path -Leaf $out))" -Encoding ASCII

$size = (Get-Item $out).Length
Write-Host "Backup verificado: $out"
Write-Host "Tamano: $size bytes"
Write-Host "SHA-256: $sha"
Write-Host "Hash guardado en: $shaFile"
