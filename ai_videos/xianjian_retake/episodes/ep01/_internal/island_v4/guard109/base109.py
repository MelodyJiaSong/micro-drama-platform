from pathlib import Path
import numpy as np,hashlib,os,json,subprocess as sp,sys,shutil,math
W=Path(__file__).resolve().parent;F=W.parent/'film108';E=W.parents[2];D=E.parent.parent;R=D.parent.parent
lab=R.parent/'cinematic_combat/_internal';G=lab/'action109';O=lab/'action108'
os.chdir(R);sys.path.insert(0,str(R))
pre=E/'previews';out=pre/'ep03_grove_guard109';game=pre/'ep03_guard_game109'
def rd(p):return json.loads(Path(p).read_text(encoding='utf8'))
def save(p,j):Path(p).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p):return Path(p).resolve().relative_to(R).as_posix()
def ff(*a):sp.run(['ffmpeg','-v','error','-y','-nostdin','-filter_threads','4','-filter_complex_threads','4',*map(str,a)],check=True)
orig=rd(pre/'ep03_grove_native108/preview.json')
assert orig['editVersion']=='f7d89af8d94a'

