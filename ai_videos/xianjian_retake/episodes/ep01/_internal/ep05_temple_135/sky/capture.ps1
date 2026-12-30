param([string]$Mode="samples",[int]$Width=1024,[int]$First=0,[int]$Last=719,[string]$Run="r1")
$ErrorActionPreference='Stop'
$env:PYTHONUTF8="1"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONPATH=(Get-Location).Path
$root=(Resolve-Path -LiteralPath '.audit/xj138').Path
$project=Join-Path $root 'Temple'
$folder=Join-Path $root "frames/$Run"
$null=New-Item -ItemType Directory -Force -Path $folder
$env:S58_OUT=$folder
$env:S58_MODE=$Mode
$env:S58_SIZE="$Width"
$env:S58_FIRST="$First"
$env:S58_LAST="$Last"
$cli=(Get-Command unity -CommandType Application | Select-Object -First 1).Source
$log=Join-Path $folder "$Mode-$(Get-Date -Format 'yyyyMMdd_HHmmss_fff').log"
Write-Output $log
$argsList=@('run',('"' + $project + '"'),'--no-tail','--timeout','28800','--log-file',('"' + $log + '"'),'--','-job-worker-count','3','-force-d3d11','--burst-disable-compilation','-executeMethod','TempleProduction.Capture.Boot')
$task=Start-Process -FilePath $cli -WindowStyle Hidden -ArgumentList $argsList -RedirectStandardOutput ($log+'.out') -RedirectStandardError ($log+'.err') -PassThru
$handle=$task.Handle
while(!$task.WaitForExit(6500)){
    if((Test-Path -LiteralPath $log) -and (Select-String -LiteralPath $log -SimpleMatch "S58 START" -Quiet)){ $task.WaitForExit();break }
    foreach($editor in (Get-CimInstance Win32_Process -Filter "Name='Unity.exe'")){
        if(!$editor.CommandLine -or !$editor.CommandLine.Contains($project)){continue}
        foreach($compiler in (Get-CimInstance Win32_Process -Filter "(Name LIKE 'Unity.ILPP.%' OR Name='dotnet.exe' OR Name='bee_backend.exe' OR Name='UnityShaderCompiler.exe' OR Name='UnityPackageManager.exe') AND ParentProcessId=$($editor.ProcessId)")){
            if($compiler.Name -eq 'dotnet.exe' -and $compiler.CommandLine -notmatch 'VBCSCompiler|Roslyn|Compiler|bee_backend|Csc'){continue}
            $child=Get-Process -Id $compiler.ProcessId -ErrorAction SilentlyContinue
            if($child -and $child.PriorityClass -eq 'BelowNormal'){
                try{$child.PriorityClass='Normal'}catch{Write-Output "Compiler finished"}
            }
        }
    }
}
$task.Refresh()
if(Test-Path -LiteralPath $log){
    Select-String -LiteralPath $log -Pattern 'S58 |error CS|Shader error|Exception:|Aborting batchmode' | ForEach-Object {$_.Line} | Select-Object -Last 28
}
if(!(Test-Path -LiteralPath $log) -or ($null -ne $task.ExitCode -and $task.ExitCode -ne 0) -or !(Select-String -LiteralPath $log -SimpleMatch "S58 FINISH" -Quiet) -or (Select-String -LiteralPath $log -Pattern 'error CS|Shader error|Exception:|Aborting batchmode' -Quiet)){
    Get-Content -LiteralPath ($log+'.err') -Tail 14 -Encoding utf8
    throw 'S58 batch did not finish'
}
