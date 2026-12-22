param([switch]$InstallAutoStart)
$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$repoRoot = [IO.Path]::GetFullPath((Join-Path $projectRoot '../..'))
$stateRoot = Join-Path $repoRoot '.audit/rsi_content_agent'
New-Item -ItemType Directory -Path $stateRoot -Force | Out-Null
$stopMarker = Join-Path $stateRoot 'stop.requested'
if (Test-Path -LiteralPath $stopMarker) { Remove-Item -LiteralPath $stopMarker }
$supervisor = Join-Path $projectRoot 'supervise.ps1'
if ($InstallAutoStart) {
    $startupFolder = [Environment]::GetFolderPath('Startup')
    $shortcutPath = Join-Path $startupFolder 'RSI Content Agent.lnk'
    $shellObject = New-Object -ComObject WScript.Shell
    $shortcut = $shellObject.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = (Get-Command powershell.exe).Source
    $shortcut.Arguments = '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $supervisor + '"'
    $shortcut.WorkingDirectory = $repoRoot
    $shortcut.WindowStyle = 7
    $shortcut.Description = '本地短剧知识与进化服务；登录时启动，可由 stop.ps1 停止'
    $shortcut.Save()
    @{ installed = $true; mode = 'current-user-login'; shortcut = $shortcutPath; installed_at = [DateTime]::UtcNow.ToString('o') } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $stateRoot 'startup.json') -Encoding UTF8
}
$arguments = @('-NoProfile', '-WindowStyle', 'Hidden', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $supervisor + '"'))
Start-Process -FilePath powershell.exe -ArgumentList $arguments -WorkingDirectory $repoRoot -WindowStyle Hidden | Out-Null
Write-Output '启动请求已提交。UI: http://127.0.0.1:8790 。请以 /api/state 的实际心跳为准。'
