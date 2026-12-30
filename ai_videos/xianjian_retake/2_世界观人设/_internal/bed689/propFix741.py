"""仅执行明确指定的一张回廊定装图原件局修。先检查旧件指纹，经共用脚本自动落盘请求。"""
import sys,os,subprocess,hashlib,json,re
from pathlib import Path
R=Path(__file__).resolve().parent
base=Path.cwd().resolve()
sys.path.insert(0,str(base))
from tools.service_request import RequestLog
from tools.asset_registry import photo_events
from PIL import Image
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return str(p.relative_to(base))
def one(task,source,slot,promptFile,*more):
 v='loft'+task
 assert re.fullmatch(r'loft(?:After)?[1-9][0-9]+',v)and slot in ['plan','wide','side','front','reverse']
 folder=R/'photos'/v
 pic=folder/(slot+'.png');pf=folder/(slot+'.txt')
 prompt=Path(promptFile).read_text('utf8').strip()
 assert 40<len(prompt)<4096 and '16:9' in prompt
 refs=[R/'photos'/('loft'+source)/(slot+'.png')]+[R/'photos'/(q+'.png')for q in more]
 assert not pic.exists()and not pf.exists() and not pic.with_suffix('.submitting').exists()
 assert all(p.is_file() and p.is_relative_to(R/'photos') and '..' not in p.parts for p in refs)
 log=RequestLog(pic)
 assert log.path==base/'ai_videos/xianjian_retake/_internal/request_log.md'and log.path.exists()and os.access(log.path,os.W_OK)
 source_map={}
 for key,e in photo_events(log.path).items():
  path=e.get('request',{}).get('target')
  if path and Path(path).resolve()==pic:raise RuntimeError('同路径存在请求，须按原请求查证。')
  if path and Path(path).resolve() in refs and e.get('result',{}).get('response',{}).get('returncode')==0:
   source_map[Path(path).resolve()]=key
 assert all(r in source_map for r in refs),source_map
 for r in refs:
  with Image.open(r)as im:
   assert im.width>=1400 and .51<im.height/im.width<.62
   im.verify()
  print('ref',rel(r),source_map[r],sha(r),flush=True)
 folder.mkdir(exist_ok=True)
 with pf.open('x',encoding='utf8')as f:f.write(prompt+'\n')
 with pic.with_suffix('.submitting').open('x')as fp:fp.write(str(os.getpid()))
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(pic),'--prompt-file',rel(pf)]
 for r in refs:cmd+=['--ref',rel(r)]
 run=subprocess.run(cmd+['--timeout','1500'],check=False)
 entries=[(key,e)for key,e in photo_events(log.path).items()if e.get('request',{}).get('target')and Path(e['request']['target']).resolve()==pic]
 print('audit',[(key,ev.get('result',{}).get('response',{}).get('returncode'))for key,ev in entries],flush=True)
 assert len(entries)==1 and run.returncode==0 and entries[0][1]['result']['response']['returncode']==0
 assert [q['sha256']for q in entries[0][1]['request']['request']['references']]==[sha(r)for r in refs]
 with Image.open(pic)as im:
  print('result',rel(pic),im.size,im.format,sha(pic),flush=True)
  assert im.width>=1400 and .51<im.height/im.width<.62 and im.format=='PNG'
  im.verify()
 pic.with_suffix('.submitting').unlink()
if __name__=='__main__':one(*sys.argv[1:])
