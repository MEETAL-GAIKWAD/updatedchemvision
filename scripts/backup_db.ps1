# Backup SQLite database and uploaded reaction images into a timestamped folder.
param(
    [string]$BackupRoot = ".\backups"
)

$ErrorActionPreference = "Stop"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$dest = Join-Path $BackupRoot "chemvision-$stamp"
New-Item -ItemType Directory -Path $dest -Force | Out-Null

$dbPath = ".\backend\app.db"
if (Test-Path $dbPath) {
    Copy-Item $dbPath (Join-Path $dest "app.db")
    Write-Host "Backed up database to $dest\app.db"
} else {
    Write-Warning "Database file $dbPath not found."
}

$uploadsPath = ".\backend\uploads"
if (Test-Path $uploadsPath) {
    Copy-Item $uploadsPath (Join-Path $dest "uploads") -Recurse
    Write-Host "Backed up uploads to $dest\uploads"
}
