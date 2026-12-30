"""只运行余杭工程内已声明的测量；逐任务写入回执，断点续跑。"""
import sys,subprocess,hashlib,json,os,time
from pathlib import Path
R=Path(__file__).resolve().parent
v=sys.argv[1]
assert v in ('m39','m40','m41','m42','m43','m44','m45','m46','m47','m48','m49','m50','m51')
m=R/v
bl=Path('C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')
out=m/'checks729';out.mkdir(exist_ok=True)
def sha(file):
 with file.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def run(script,*args):
 targets=['yuhang','yuhang_after']
 if len(args)==1 and args[0] in targets:targets=[args[0]]
 if len(args)>1 and args[0] in targets and args[1] not in targets:targets=[args[0]]
 for k in targets:
  if not (m/(k+'_daylight.json')).exists():raise FileNotFoundError(k)
 files=[m/(k+'_'+suffix)for k in targets for suffix in ('689.blend','layout.json')]+[R/(script+'.py')]
 command=[str(bl),'-b','--factory-startup','-t','4','--python-exit-code','1','-P',str(files[-1]),'--',v,*args]
 name='_'.join([script,*args])
 if len(name)>72:
  name=name[:47]+'_'+hashlib.sha256(name.encode('utf8')).hexdigest()[:18]
 record=out/(name+'.json')
 source={p.name:sha(p)for p in files}
 if record.exists() and json.loads(record.read_bytes())['source']==source:return
 log=out/(name+'_'+str(int(time.time()))+'.log')
 print('START',name,flush=True)
 with log.open('xb')as f:r=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT)
 print('END',name,r.returncode,flush=True)
 if not r.returncode:record.write_text(json.dumps(dict(command=command,source=source,log=log.name,digest=sha(log)),ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':
 if (m/'superseded729.txt').exists():sys.exit('此试装已由新版接替，保留已结束测量。')
 for key in sys.argv[2:]:
  if key=='geometry':
   for name in ['through','portable','measure','detailcheck','clearance','fabric698','lod698']:run(name)
  elif key=='state':
   for name in ['state695','anchor698']:run(name,'yuhang','yuhang_after')
  elif key in ('yuhang','yuhang_after'):
   run('pathsAll729' if int(v[1:])>=47 else 'pathsCorner729' if int(v[1:])==46 else 'pathsEast729' if int(v[1:])==45 else 'paths729',key)
   run('body691',key,'measure')
  elif key.startswith('render'):
   run('still729',key.split(':')[1])
  else:
   script,*args=key.split(':');run(script,*args)
