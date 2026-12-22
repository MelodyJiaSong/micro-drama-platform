param([switch]$RemoveAutoStart)
$ErrorActionPreference = 'Stop'
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$stateRoot = Join-Path $repoRoot '.audit/rsi_content_agent'
New-Item -ItemType Directory -Path $stateRoot -Force | Out-Null
Set-Content -LiteralPath (Join-Path $stateRoot 'stop.requested') -Value 'Stopped by user' -Encoding UTF8
$hostPath = Join-Path $stateRoot 'host.json'
if (Test-Path -LiteralPath $hostPath) {
    $hostInfo = Get-Content -LiteralPath $hostPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($hostInfo.pid) {
        $running = Get-CimInstance Win32_Process -Filter "ProcessId = $($hostInfo.pid)"
        if ($running -and $running.CommandLine -match 'projects\.rsi_content_agent\.apps\.api\.main') {
            # Verified exact owned module before stopping the process tree; next boot records interrupted jobs.
            & taskkill.exe /PID $hostInfo.pid /T /F | Out-Null
        }
    }
    if ($hostInfo.supervisor_pid) {
        $supervisorProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $($hostInfo.supervisor_pid)"
        $expectedScript = Join-Path $PSScriptRoot 'supervise.ps1'
        if ($supervisorProcess -and $supervisorProcess.CommandLine.Contains($expectedScript)) {
            Stop-Process -Id $hostInfo.supervisor_pid -ErrorAction SilentlyContinue
        }
    }
}
if ($RemoveAutoStart) {
    $shortcut = Join-Path ([Environment]::GetFolderPath('Startup')) 'RSI Content Agent.lnk'
    if (Test-Path -LiteralPath $shortcut) { Remove-Item -LiteralPath $shortcut }
    @{ installed = $false; mode = 'disabled' } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $stateRoot 'startup.json') -Encoding UTF8
}
Write-Output '停止标记已写入。运行中的调用将被终止并在重启时标为结果未知；历史数据保留。'
