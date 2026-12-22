$ErrorActionPreference = 'Stop'
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$stateRoot = Join-Path $repoRoot '.audit/rsi_content_agent'
$pythonPath = Join-Path $repoRoot '.venv/Scripts/python.exe'
$env:PYTHONUTF8 = '1'
$stopMarker = Join-Path $stateRoot 'stop.requested'
$mutex = New-Object Threading.Mutex($false, 'Local\RSIContentAgent8790')
if (-not $mutex.WaitOne(0)) { $mutex.Dispose(); exit 0 }
try {
    New-Item -ItemType Directory -Path $stateRoot -Force | Out-Null
    if (Test-Path -LiteralPath $stopMarker) { exit 0 }
    $failures = 0
    while (-not (Test-Path -LiteralPath $stopMarker)) {
        $startedAt = [DateTime]::UtcNow
        $process = Start-Process -FilePath $pythonPath -ArgumentList @('-m', 'projects.rsi_content_agent.apps.api.main') -WorkingDirectory $repoRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $stateRoot 'server.stdout.log') -RedirectStandardError (Join-Path $stateRoot 'server.stderr.log')
        @{ id = 'host'; pid = $process.Id; supervisor_pid = $PID; started_at = $startedAt.ToString('o'); mode = 'hidden-supervised-process'; restart_count = $failures } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $stateRoot 'host.json') -Encoding UTF8
        $process.WaitForExit()
        if (Test-Path -LiteralPath $stopMarker) { break }
        if (([DateTime]::UtcNow - $startedAt).TotalMinutes -gt 60) { $failures = 0 }
        $failures += 1
        if ($failures -ge 3) {
            @{ id = 'host'; state = 'stopped_after_repeated_failure'; failures = $failures; time = [DateTime]::UtcNow.ToString('o') } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $stateRoot 'host.json') -Encoding UTF8
            break
        }
        Start-Sleep -Seconds 30
    }
} finally { $mutex.ReleaseMutex(); $mutex.Dispose() }
