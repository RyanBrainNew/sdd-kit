$ErrorActionPreference = "Stop"
$kitRoot = Split-Path -Parent $PSScriptRoot
$launcher = Join-Path $kitRoot "sdd/launcher.py"
$python = Get-Command python -ErrorAction SilentlyContinue
if ($python) {
    & $python.Source $launcher @args
} else {
    & py -3 $launcher @args
}
exit $LASTEXITCODE
