from pathlib import Path
import json,sys,hashlib,concurrent.futures as cf,subprocess as sp,re,time,os
V=Path(__file__).resolve().parent;I=V.parent;E=I.parent;D=I.parents[2];R=I.parents[4];P=E/'previews'
def get(p):return json.loads(p.read_text('utf8'))
def write(p,s):
 p.parent.mkdir(exist_ok=True,parents=True);p.write_text(s,encoding='utf8',newline='\n')
def dump(p,x):write(p,json.dumps(x,ensure_ascii=False,indent=1)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(R).as_posix()
def script():
 sn=0;shots=[]
 for ln in (V/'story.cut').read_text('utf8').splitlines():
  if not ln.strip()or ln.startswith('#'):continue
  if ln.startswith('@'):
   pl,when,heading,loc=ln[1:].split('|');sn+=1;j=0;continue
  raw,dir,dialog=ln.split('|');sid,pic,line,cast,lens,sec,title=raw.split();j+=1
  shots.append(dict(n=len(shots)+1,sid=sid,key=f's{sn}_st{j}',scene=f's{sn}',id=f'st{j}',place=pl,time=when,heading=heading,location=loc,line=int(line),cast=cast,lens=int(lens),base=float(sec),title=title,action=dir,pic=pic,cues=[(a[0],a[1:]) for a in dialog.split('/')if a]))
 assert len(set(x['sid']for x in shots))==len(shots)
 return shots
old={str(x['n']):R/x['source'] for x in get(I/'v2/selection.json')}
def frame(t):return old[t[1:]] if t.startswith('=')else V/'rush'/t/'still.png'
def snap(x):return frame(x['pic'] if x['pic'].startswith('=') else x['sid'])
def photo(t):
 from PIL import Image
 if t['pic'].startswith('='):return
 out=snap(t);dest=out.parent;meta=dest/'source.json'
 if out.exists()or meta.exists():return
 refs=[old[n] if n in old else frame(n) for n in t['pic'].split(',')]
 if not all(z.is_file()for z in refs):print('wait',t['sid'],flush=True);return
 prefix='一张横向16:9电影摄影剧照，单画面铺满，原生高分辨率至少1920×1080。南宋江南，写实古装武侠电影，同一剧组同一原创虚构演员。参考图仅用于认脸、服饰、道具、场景连续性，精确复现人物五官发髻，重新拍摄这一个新镜头。'
 brief=prefix+t['location']+'，'+t['time']+'。'+t['action']+f" {t['lens']}mm，实景自然光，电影底片细节，暗部保留层次，皮肤及布料有触感，不美颜。演员专注对手和手上的事，视线明确，身体有真实重心，动作抓拍，画面克制有留白。无字，无标注、水印、字幕、边框，无拼版或卡通模型感。"
 src=dest/'direction.txt';write(src,brief)
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(src)]
 for r in refs:cmd+=['--ref',rel(r)]
 with meta.open('x',encoding='utf8')as f:json.dump(dict(sid=t['sid'],argv=cmd[1:],sources={rel(z):sha(z) for z in refs}),f,ensure_ascii=False)
 print('start',t['sid'],flush=True)
 with (dest/'result.log').open('wb')as log:p=sp.run(cmd,cwd=R,stdout=log,stderr=log)
 if out.exists():
  with Image.open(out)as im:sz=im.size;im.verify()
  print('image',t['sid'],sz,flush=True)
 else:print('failed',t['sid'],p.returncode,flush=True)
if __name__=='__main__':
 a=script();print(len(a),sum(r['base']for r in a),sum(len(r['cues'])for r in a),flush=True)
 if 'go'in sys.argv:
  with cf.ThreadPoolExecutor(6)as pool:list(pool.map(photo,[r for r in a if len(sys.argv)==2 or any(r['sid'].startswith(p) for p in sys.argv[2:])]))
