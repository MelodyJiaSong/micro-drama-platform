import sys,os,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
assert here.parent.name=='review' and here.name in ('vow01','wedding01')
temp=here/'blender_tmp'
temp.mkdir(exist_ok=True)
for k in ['TEMP','TMP','TMPDIR','BLENDER_USER_CONFIG','BLENDER_USER_DATAFILES','BLENDER_USER_SCRIPTS','BLENDER_USER_EXTENSIONS','BLENDER_USER_RESOURCES','BLENDER_USER_CACHE']:
    os.environ[k]=str(temp)
os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='4',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
p=Path(sys.argv[1]).resolve()
assert p.suffix=='.blend'
s=here/sys.argv[2]
assert s.resolve().parent==here and s.suffix=='.py'
cmd=[r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe','--background','--factory-startup','--offline-mode','--disable-autoexec','-t','4',str(p),'--python-exit-code','1','--python',str(s)]
with (here/(s.stem+'_run.txt')).open('x',encoding='utf8') as f:
    print(' '.join(cmd),file=f,flush=True)
    res=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    print('exit',res.returncode,file=f)
sys.exit(res.returncode)
