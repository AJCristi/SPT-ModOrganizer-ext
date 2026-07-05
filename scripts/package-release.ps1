param(
    [string]$Version = "1.0",
    [string]$OutputDirectory = "dist"
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$PluginPath = Join-Path $RepoRoot "plugins\basic_games\games\game_spt.py"

if (-not (Test-Path -LiteralPath $PluginPath -PathType Leaf)) {
    throw "Missing plugin file: $PluginPath"
}

$SafeVersion = $Version.Trim()
if ([string]::IsNullOrWhiteSpace($SafeVersion)) {
    $SafeVersion = "dev"
}
$SafeVersion = $SafeVersion.TrimStart("v")

$OutputRoot = Join-Path $RepoRoot $OutputDirectory
$OutputPath = Join-Path $OutputRoot "SPT-ModOrganizer-ext-v$SafeVersion.zip"
$Stage = Join-Path ([System.IO.Path]::GetTempPath()) ("SPT-ModOrganizer-ext-" + [guid]::NewGuid().ToString("N"))

try {
    New-Item -ItemType Directory -Path (Join-Path $Stage "plugins\basic_games\games") -Force | Out-Null
    Copy-Item -LiteralPath $PluginPath -Destination (Join-Path $Stage "plugins\basic_games\games\game_spt.py")

    New-Item -ItemType Directory -Path $OutputRoot -Force | Out-Null
    if (Test-Path -LiteralPath $OutputPath) {
        Remove-Item -LiteralPath $OutputPath -Force
    }

    Compress-Archive -Path (Join-Path $Stage "plugins") -DestinationPath $OutputPath -CompressionLevel Optimal
    Write-Output $OutputPath
}
finally {
    if (Test-Path -LiteralPath $Stage) {
        Remove-Item -LiteralPath $Stage -Recurse -Force
    }
}
