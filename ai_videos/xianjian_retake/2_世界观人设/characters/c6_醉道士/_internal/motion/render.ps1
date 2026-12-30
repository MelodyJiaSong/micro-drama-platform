param(
    [string]$Revision='v001',
    [string]$Mode='preview',
    [string]$Cues='all',
    [int]$Width=1280,
    [string]$Project='',
    [string]$OutputFolder=''
)
$ErrorActionPreference='Stop'
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
if (!$Project) { $Project=Join-Path $PSScriptRoot '../../C6Motion' }
$Project=(Resolve-Path -LiteralPath $Project).Path
if (!$OutputFolder) { $OutputFolder=Join-Path $PSScriptRoot "takes/$Revision" }
$null=New-Item -ItemType Directory -Force -Path $OutputFolder
$env:C6_OUT=(Resolve-Path -LiteralPath $OutputFolder).Path
$env:C6_MODE=$Mode
$env:C6_CUES=$Cues
$env:C6_WIDTH="$Width"
$env:C6_FFMPEG=(Get-Command ffmpeg -CommandType Application | Select-Object -First 1).Source
$cli=(Get-Command unity -CommandType Application | Select-Object -First 1).Source
$stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$log=Join-Path $env:C6_OUT "$Mode-$stamp.log"
Write-Output "$log $Cues"
$argsList=@('run',('"' + $Project + '"'),'--no-tail','--timeout','28800','--log-file',('"' + $log + '"'),'--','-job-worker-count','3','-force-d3d11','-executeMethod','C6.Export.Boot')
$child=Start-Process -FilePath $cli -WindowStyle Hidden -ArgumentList $argsList -RedirectStandardOutput ($log+'.out') -RedirectStandardError ($log+'.err') -PassThru
$handle=$child.Handle
while(!$child.WaitForExit(4800)){
    if((Test-Path -LiteralPath $log) -and (Select-String -LiteralPath $log -SimpleMatch 'C6 START' -Quiet)) {
        $child.WaitForExit();break
    }
    foreach($editor in (Get-CimInstance Win32_Process -Filter "Name='Unity.exe' AND ParentProcessId=$($child.Id)" -ErrorAction SilentlyContinue)){
        if(!$editor.CommandLine.Contains($Project)){continue}
        foreach($compiler in (Get-CimInstance Win32_Process -Filter "(Name LIKE 'Unity.ILPP.%' OR Name='dotnet.exe') AND ParentProcessId=$($editor.ProcessId)" -ErrorAction SilentlyContinue)){
            if($compiler.Name -eq 'dotnet.exe' -and $compiler.CommandLine -notmatch 'VBCSCompiler|Roslyn|Compiler|bee_backend|Csc'){continue}
            $task=Get-Process -Id $compiler.ProcessId -ErrorAction SilentlyContinue
            if($task -and $task.PriorityClass -eq 'BelowNormal'){
                try{$task.PriorityClass='Normal'} catch{Write-Output "Compiler finished"}
            }
        }
    }
}
$child.Refresh()
if(Test-Path -LiteralPath $log) {
    Select-String -LiteralPath $log -Pattern 'C6 (DONE|START|FINISH)|error CS|Shader error|Exception:|Aborting batchmode'| ForEach-Object {$_.Line} | Select-Object -Last 36
}
if(!(Test-Path -LiteralPath $log) -or ($null -ne $child.ExitCode -and $child.ExitCode -ne 0) -or !(Select-String -LiteralPath $log -SimpleMatch "C6 FINISH $Mode" -Quiet) -or (Select-String -LiteralPath $log -Pattern 'error CS|Shader error|Exception:|Aborting batchmode' -Quiet)){
    Get-Content -LiteralPath ($log+'.err') -Tail 14 -Encoding utf8
    throw 'C6 batch did not finish'
}
