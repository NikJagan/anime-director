[CmdletBinding()]
param([string]$Question, [switch]$Check, [string]$CodexPath)
$ErrorActionPreference = 'Stop'
if (-not $CodexPath) {
    $installed = Get-Command codex.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($installed) { $CodexPath = $installed.Source }
    elseif (Get-Command Get-AppxPackage -ErrorAction SilentlyContinue) {
        $package = Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1
        if ($package) { $CodexPath = Join-Path $package.InstallLocation 'app/resources/codex.exe' }
    }
}
if (-not $CodexPath -or -not (Test-Path -LiteralPath $CodexPath -PathType Leaf)) {
    throw 'Supply -CodexPath with the full location of your installed codex.exe.'
}
if ($Check) {
    & $CodexPath --version
    exit $LASTEXITCODE
}
if ([string]::IsNullOrWhiteSpace($Question)) { throw 'Pass a review question with -Question.' }
$OutputEncoding = [Text.UTF8Encoding]::new($false)
$Question | & $CodexPath exec --sandbox read-only --ephemeral -C (Split-Path -Parent $PSScriptRoot) -
exit $LASTEXITCODE
