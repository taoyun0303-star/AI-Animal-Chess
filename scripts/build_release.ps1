[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$Version = "1.0.0"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$OutputDirectory = Join-Path $ProjectRoot "dist"
$StageDirectory = Join-Path $OutputDirectory "Animal-Chess-AI-$Version"
$ArchivePath = Join-Path $OutputDirectory "Animal-Chess-AI-$Version.zip"

New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
if (Test-Path $StageDirectory) {
    Remove-Item -Recurse -Force -LiteralPath $StageDirectory
}
if (Test-Path $ArchivePath) {
    Remove-Item -Force -LiteralPath $ArchivePath
}
New-Item -ItemType Directory -Force -Path $StageDirectory | Out-Null

$ExcludedDirectoryParts = @(
    ".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "dist", "data\exports"
)
$ExcludedFilePatterns = @("*.db", "*.db-journal", "*.pkl", "training_log*.csv", "hit_rate_log.csv")

Get-ChildItem -LiteralPath $ProjectRoot -Recurse -File | ForEach-Object {
    $relativePath = $_.FullName.Substring($ProjectRoot.Length).TrimStart("\")
    $fileName = $_.Name
    $directoryExcluded = $ExcludedDirectoryParts | Where-Object {
        $relativePath -eq $_ -or $relativePath.StartsWith("$_\")
    }
    $fileExcluded = $ExcludedFilePatterns | Where-Object { $fileName -like $_ }
    if ($directoryExcluded -or $fileExcluded) {
        return
    }

    $destination = Join-Path $StageDirectory $relativePath
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destination) | Out-Null
    Copy-Item -LiteralPath $_.FullName -Destination $destination
}

Compress-Archive -Path $StageDirectory -DestinationPath $ArchivePath -CompressionLevel Optimal
Remove-Item -Recurse -Force -LiteralPath $StageDirectory
Write-Host "Release archive created: $ArchivePath"
