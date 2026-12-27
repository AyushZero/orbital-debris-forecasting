param([int]$Port = 8765, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
$oldPath = $env:PYTHONPATH
$oldThreads = $env:OMP_NUM_THREADS
try {
    $env:PYTHONPATH = '.deps'
    $env:OMP_NUM_THREADS = '1'
    $options = @('-m', 'orbital_lab.server', '--port', $Port)
    if ($NoBrowser) { $options += '--no-browser' }
    python @options
    if ($LASTEXITCODE -ne 0) { throw 'Orbit Lab stopped with a Python error' }
} finally {
    $env:PYTHONPATH = $oldPath
    $env:OMP_NUM_THREADS = $oldThreads
    Pop-Location
}
