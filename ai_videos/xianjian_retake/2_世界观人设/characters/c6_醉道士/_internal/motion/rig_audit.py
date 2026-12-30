"""本机《回风》握位测试的独立复算，使用新制作的 c6 引剑轨迹，不依赖旧动画。"""
from pathlib import Path
from hashlib import sha256
import json
import os
import shutil
import struct
import tempfile
import subprocess
import numpy as np

p=Path(__file__).resolve().parent
source=Path('C:/workspace/Rainbell')
work=Path(tempfile.gettempdir())/'C6_J43_125/rig'
editor=Path(os.environ['ProgramFiles'])/'Unity/Hub/Editor/6000.7.1f1/Editor/Unity.exe'
for d in ['Assets/Editor','ProjectSettings','Packages']:
    (work/d).mkdir(exist_ok=True,parents=True)
bench=source/'Forge/ArmBench.cs'
shutil.copyfile(bench,work/'Assets/Editor/ArmBench.cs')
shutil.copyfile(source/'ProjectSettings/ProjectVersion.txt',work/'ProjectSettings/ProjectVersion.txt')
(work/'Packages/manifest.json').write_text(json.dumps({'dependencies':{'com.unity.animation.rigging':'6.7.0','com.unity.modules.animation':'1.0.0','com.unity.modules.jsonserialize':'1.0.0'}}))
n=271
def unit(v):
    return np.asarray(v)/np.linalg.norm(v)
rows=[]
for t in np.linspace(0,1,n):
    pair=[]
    phase=t*t*(3-2*t)*np.pi
    for sign in (-1,1):
        shoulder=np.array([sign*.182+.07*np.sin(phase),1.413-.085*np.sin(phase*1.5),sign*.07*np.sin(phase)])
        tip=shoulder+np.array([sign*(.04+.18*np.sin(phase)),-.43*np.cos(phase),-.29-.15*np.sin(phase)])
        pole=shoulder+[sign*.37,-.38,.04]
        forward=unit([sign*.3,np.sin(phase),-.82])
        side=unit(np.cross([0,1,0],forward))
        up=np.cross(forward,side)
        pair.append([shoulder,[sign*.16,-.28,-.045],[sign*-.03,-.13,-.31],tip,pole,forward,up])
    rows.append(pair)
a=np.array(rows,dtype='<f4')
(work/'input.f32').write_bytes(struct.pack('<i',n)+a.tobytes())
log=work/'compile.log'
subprocess.run([editor,'-batchmode','-nographics','-quit','-projectPath',work,
                '-logFile',log,'-job-worker-count','2','-executeMethod','ArmBench.Bake'],
               check=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=1200)
shutil.copyfile(log,p/'test_projects/rig/short_path.log')
text=log.read_text(encoding='utf8',errors='replace')
probe=[s for s in text.splitlines() if 'RIGPROBE ' in s and 'poses with Hint' in s]
assert len(probe)==2, probe
r=np.fromfile(work/'output.f32','<f4').reshape(2,n,2,6,3)
def maximum(x):return float(np.max(np.linalg.norm(x,axis=-1)))
d=dict(editor='6000.7.1f1',package=json.loads((work/'Packages/packages-lock.json').read_text(encoding='utf-8-sig'))['dependencies']['com.unity.animation.rigging']['version'],
       source=str(bench),sourceHash=sha256(bench.read_bytes()).hexdigest(),originalUnchanged=bench.read_bytes()==(work/'Assets/Editor/ArmBench.cs').read_bytes(),
       poses=n,experiment=probe,targetError=maximum(r[:,:,:,2]-a[:,:,3]),wristForwardError=maximum(r[:,:,:,5]-a[:,:,5]),
       elbowShiftMetres=maximum(r[0,:,:,1]-r[1,:,:,1]),inputHash=sha256((work/'input.f32').read_bytes()).hexdigest(),outputHash=sha256((work/'output.f32').read_bytes()).hexdigest())
print(d)
assert d['targetError']<.001 and d['wristForwardError']<.002
(p/'rig_audit.json').write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
