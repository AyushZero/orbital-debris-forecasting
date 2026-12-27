param([int]$Port = 8765, [switch]$NoBrowser)
& (Join-Path $PSScriptRoot 'Start-OrbitLab.ps1') -Port $Port -NoBrowser:$NoBrowser
