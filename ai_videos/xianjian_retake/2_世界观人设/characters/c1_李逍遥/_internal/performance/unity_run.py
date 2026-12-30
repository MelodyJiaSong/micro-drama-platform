"""Start only the C1 Unity CLI process, wait and monitor its own workers. Never bind to a shared Editor."""
from pathlib import Path
import sys,subprocess,time,os,re,shutil,ctypes as ct
from ctypes import wintypes as wt
home=Path(__file__).resolve().parent
project=home.parents[1]/'C1Motion'
class Entry(ct.Structure):
    _fields_=[('size',wt.DWORD),('usage',wt.DWORD),('pid',wt.DWORD),('heap',ct.c_size_t),('module',wt.DWORD),('threads',wt.DWORD),('parent',wt.DWORD),('priority',wt.LONG),('flags',wt.DWORD),('name',ct.c_wchar*260)]
def workers(pid):
    # On busy Windows desktops the ILPP helper sometimes receives no time at BelowNormal.
    # Apply only NORMAL to this child tree. No system settings or existing editors are changed.
    k=ct.WinDLL("kernel32")
    k.CreateToolhelp32Snapshot.restype=wt.HANDLE
    k.OpenProcess.restype=wt.HANDLE
    k.CloseHandle.argtypes=[wt.HANDLE]
    snap=k.CreateToolhelp32Snapshot(2,0)
    try:
        e=Entry();e.size=ct.sizeof(e);rows={}
        ok=k.Process32FirstW(wt.HANDLE(snap),ct.byref(e))
        while ok:
            rows[e.pid]=(e.parent,e.priority,e.name)
            ok=k.Process32NextW(wt.HANDLE(snap),ct.byref(e))
        ps={pid}
        for _ in range(5):ps.update(x for x,(parent,_,_) in rows.items() if parent in ps)
        for x in ps-{pid}:
            parent,pr,n=rows[x]
            if pr>=8 or n.lower() not in ('dotnet.exe','unity.ilpp.runner.exe','unity.ilpp.trigger.exe','bee_backend.exe','unityshadercompiler.exe'):continue
            h=k.OpenProcess(0x1200,False,x)
            if h:
                try:
                    if k.GetPriorityClass(wt.HANDLE(h))==0x4000:k.SetPriorityClass(wt.HANDLE(h),0x20)
                finally:k.CloseHandle(h)
    finally:k.CloseHandle(snap)
def start(tag,options,base=project):
    if not re.fullmatch(r'[A-Za-z0-9_-]+',tag):raise ValueError(tag)
    if not (base/'Assets/C1/Editor/Batch.cs').is_file():raise FileNotFoundError(base)
    log=home/'runtime'/(tag+'.log')
    if log.exists():raise ValueError("Use a new private log per launch")
    env=dict(os.environ,DOTNET_PROCESSOR_COUNT='4',DOTNET_EnableDiagnostics='0',DOTNET_CLI_TELEMETRY_OPTOUT='1',OMP_NUM_THREADS='2')
    cli=shutil.which('unity')
    print('C1',tag,'Unity CLI',cli,flush=True)
    cmd=[cli,'run',str(base),'--no-tail','--no-accelerator','--log-file',str(log),'--','-job-worker-count','4','-force-d3d11','--burst-disable-compilation','-executeMethod','C1.Ed.Batch.Run','-c1']+options
    t=time.monotonic()
    with subprocess.Popen(cmd,env=env,creationflags=subprocess.CREATE_NO_WINDOW) as worker:
        while worker.poll() is None:
            workers(worker.pid)
            try:worker.wait(timeout=2.3)
            except subprocess.TimeoutExpired:pass
    if log.exists():
        for line in log.read_text('utf8',errors='replace').splitlines():
            if any(x in line for x in ('[C1]','error CS','Shader error','Exception:','Assertion failed','Batchmode quit successfully')):print(line[:260])
    print(f'C1 {tag} rc={worker.returncode} elapsed={time.monotonic()-t:.1f}s')
    return worker.returncode
if __name__=='__main__':sys.exit(start(sys.argv[1],sys.argv[2:]))
