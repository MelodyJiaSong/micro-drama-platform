param([Parameter(ValueFromRemainingArguments=$true)][string[]]$Options)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    $python=(Get-Command python).Source
    $homeDir=Split-Path $python
    $dll=& $python -c "import sys;print('python%d%d.dll'%sys.version_info[:2])"
    $env:PYTHONPATH="$PSScriptRoot\_internal\deps"
    if (!(Test-Path _internal/deps/moderngl)) { & $python -m pip install --target _internal/deps moderngl==5.13.0 glcontext==3.2.0 numpy Pillow }
    if (!(Test-Path _internal/gpu.exe)) {
        $vs='C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\Tools\Launch-VsDevShell.ps1'
        if (Test-Path $vs) {
            & $vs -Arch amd64 -HostArch amd64 -SkipAutomaticLocation | Out-Null
            cl.exe /nologo /O2 _internal/gpu.c /Fo_internal/gpu.obj /Fe_internal/gpu.exe
        }
    }
    if ((Test-Path _internal/gpu.exe) -and (Test-Path "$homeDir\$dll")) {
        $env:PYTHONHOME=$homeDir
        & .\_internal\gpu.exe "$homeDir\$dll" $python film.py @Options
    } else { & $python film.py @Options }
    if ($LASTEXITCODE -ne 0) {throw "Render failed ($LASTEXITCODE)"}
} finally { Pop-Location }
