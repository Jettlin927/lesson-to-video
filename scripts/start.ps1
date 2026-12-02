param(
    [string]$Workspace = (Get-Location).Path,
    [string]$Runtime = (Join-Path $env:USERPROFILE '.lesson-to-video\runtime'),
    [string]$Config = (Join-Path $env:USERPROFILE '.lesson-to-video\config.json'),
    [switch]$CheckOnly
)
$ErrorActionPreference = 'Stop'
$scriptRoot = $PSScriptRoot

function Find-Python {
    $candidates = @()
    $command = Get-Command python -ErrorAction SilentlyContinue
    if ($command -and $command.Source -notlike '*\WindowsApps\*') { $candidates += $command.Source }
    $launcher = Get-Command py -ErrorAction SilentlyContinue
    if ($launcher) {
        $reported = & $launcher.Source -3 -c 'import sys; print(sys.executable)' 2>$null
        if ($LASTEXITCODE -eq 0) { $candidates += $reported }
    }
    $candidates += @(Get-ChildItem -LiteralPath "$env:LOCALAPPDATA\Programs\Python" -Filter python.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName)
    foreach ($candidate in ($candidates | Select-Object -Unique)) {
        & $candidate -c 'import sys,venv; raise SystemExit(0 if sys.version_info >= (3,10) else 1)' 2>$null
        if ($LASTEXITCODE -eq 0) { return $candidate }
    }
    return $null
}

$runtimePython = Join-Path $Runtime 'Scripts\python.exe'
if (!(Test-Path -LiteralPath $runtimePython)) {
    $pythonCommand = Find-Python
    if (!$pythonCommand) {
        if ($CheckOnly) { throw 'Python 3.10+ missing. Run start.ps1 without -CheckOnly to install.' }
        $wingetCommand = Get-Command winget -ErrorAction SilentlyContinue
        if (!$wingetCommand) { throw 'Python and winget are missing. Install Python 3.12 from https://www.python.org/downloads/windows/ then rerun this script.' }
        & $wingetCommand.Source install --id Python.Python.3.12 --exact --scope user --silent --accept-package-agreements --accept-source-agreements
        if ($LASTEXITCODE -ne 0) { throw "Python installation failed (exit $LASTEXITCODE). See installer output." }
        $pythonCommand = Find-Python
        if (!$pythonCommand) { throw 'Python installed but could not be found. Restart the terminal and rerun start.ps1.' }
    }
    if ($CheckOnly) { throw 'Isolated runtime missing. Run start.ps1 without -CheckOnly to create it.' }
    & $pythonCommand -m venv $Runtime
    if ($LASTEXITCODE -ne 0) { throw 'Isolated Python environment creation failed. See venv output.' }
}
& $runtimePython -m pip --version *> $null
if ($LASTEXITCODE -ne 0) {
    if ($CheckOnly) { throw 'pip missing in the isolated runtime.' }
    & $runtimePython -m ensurepip --upgrade
    if ($LASTEXITCODE -ne 0) { throw 'pip bootstrap failed. See ensurepip output.' }
}
Write-Output "Use this Python for every later skill command: $runtimePython"
$doctorArgs = @((Join-Path $scriptRoot 'doctor.py'), '--workspace', $Workspace, '--config', $Config)
if (!$CheckOnly) { $doctorArgs += '--fix' }
& $runtimePython @doctorArgs
exit $LASTEXITCODE
