from see8 import *
from integrate import mapkey
import shelf
from tools import scene_board
from urllib.parse import parse_qs,urlparse
def dest(n):return p/f'ep{n:02}_arc_v8'if n in (3,4)else new(n)
def url(n):return '/episode-preview?path='+rel(dest(n))+'&audio=1'
indices={k:j for j,a in enumerate(sets8)for k in a[0]}
def replace8(v):
 for n in (3,4):v=v.replace(new(n).name,dest(n).name)
 return v
def revised(k):
 return frame(k)if k in indices and frame(k).exists()else get(k)
def convert(d):
 paths={rel(get(k)):rel(revised(k))for k in indices if frame(k).exists()}
 def change(q):
  if isinstance(q,list):
   for v in q:change(v)
  if not isinstance(q,dict):return
  for k,v in q.items():
   if isinstance(v,str)and v in paths:
    q[k]=paths[v]
    if 'mtime'in q:q['mtime']=stamp(q[k])
   elif isinstance(v,(dict,list)):change(v)
 change(d)
def build8(n):
 folder=dest(n);folder.mkdir(exist_ok=True,parents=True)
 origin=new(n);source=read(origin/'audio_preview.json')
 m=copy.deepcopy(source);m['version']=folder.name
 m['eyebrow']='仙剑奇侠传 · LY45 故事板 v8'
 m['title']=m['title']+' · LY45'
 for row in m['navigation']:row['href']=replace8(row['href'])
 convert(m)
 hits=[]
 for i in m['items']:
  if any('/lockLY45/'in q['image']for q in i['frames']):
   groups0=i['referencePacks']
   identity=next(group for group in groups0 if group['key'].startswith('ly45_'))
   identity['label']='灵儿定妆 LY45'
   if not any(v['path']==rel(sheet) for v in identity['images']):
    identity['images'].append(dict(path=rel(sheet),tag='@图片2',name='LY45 · 全身正侧背',role='赵灵儿 · 定妆',mtime=stamp(sheet)))
   groups0.remove(identity);groups0.insert(0,identity)
  for q in i['frames']:
   if 'recut/new/'in q['image']:
    k=int(Path(q['image']).stem.split('_')[-1]);hits.append([k,i['chapter'],i['shot'],q['t']])
    assert sha(get(k))!=sha(q['image'])and sha(before(k))!=sha(q['image'])
   if q['image'].startswith(rel(origin)+'/'):
    f=root/q['image'];g=folder/f.relative_to(origin);promote(f,g);q['image']=rel(g)
  i['image']=i['frames'][0]['image']
  for pack in i.get('referencePacks',[]):
   for pic0 in pack['images']:
    if pic0['path'].startswith(rel(origin)+'/'):
     f=root/pic0['path'];g=folder/f.relative_to(origin);promote(f,g);pic0.update(path=rel(g),mtime=stamp(g))
 digits={i[0]for i in hits}
 assert digits=={k for k in indices if rows[k]['n']==n and frame(k).exists()}and digits
 print('EP',n,len(digits),'replaced',len(hits),'slots')
 save(v8/f'hits{n}.json',hits)
 track=folder/'_internal/review.m4a';promote(root/m['audio'],track);m['audio']=rel(track)
 assert sha(track)==sha(source['audio'])
 for name in m['downloads']:
  key=name['file'];a=origin/key;g=folder/key
  lines=[q for v in m['items']for q in v['frames']]
  with zipfile.ZipFile(a)as zi,zipfile.ZipFile(g,'w')as zo:
   records=list(csv.reader(io.StringIO(zi.read('shots.csv').decode('utf-8-sig'))))[1:]
   assert len(records)==len(lines)
   targets={x[4]:f['image']for x,f in zip(records,lines)}
   for entry in zi.namelist():
    if entry in targets:zo.write(targets[entry],entry)
    else:zo.writestr(entry,zi.read(entry))
  with zipfile.ZipFile(g)as z:
   assert z.testzip()==None
   for k,v in targets.items():assert z.read(k)==Path(v).read_bytes()
   assert z.read('assets/LY45.png')==src.read_bytes()
 for k in ('cues','duration','chapters'):assert m[k]==source[k]
 assert 'lock75/frames/'not in str(m)
 save(folder/'audio_preview.json',m)
def qc(n):
 for task in ['through','browserqa']:
  code=(w/(task+'.py')).read_text(encoding='utf8').replace('from publish import *','from cut8 import *; new=dest;link=url;w=v8')
  txt(w/(task+'8.py'),code)
 def run(task):
  with (v8/(task+str(n)+'.log')).open('w',encoding='utf8')as fp:return subprocess.run([sys.executable,str(w/(task+'8.py')),str(n)],stdout=fp,stderr=subprocess.STDOUT).returncode
 with cf.ThreadPoolExecutor(2)as pool:out=list(pool.map(run,['through','browserqa']))
 print(n,out,flush=True);assert out==[0,0]
def audit(n):
 f=dest(n)/'audio_preview.json';m=read(f);base=read(new(n)/'audio_preview.json')
 seen=read(v8/f'through{n}.json');meta=read(v8/f'web{n}.json')
 assert sha(f)==seen['sha']==meta['digest']
 assert sha(m['audio'])==sha(base['audio'])
 assert len(m['items'])==len(base['items'])
 for item,prev0 in zip(m['items'],base['items']):
  assert all(item[k]==prev0[k]for k in ['t','end','shot','chapter'])
  assert [h['t']for h in item['frames']]==[h['t']for h in prev0['frames']]
  refs=[q['path']for pack in item.get('referencePacks',[])for q in pack['images']]
  for q in refs:assert Path(q).exists()
  for x,y in zip(item['frames'],prev0['frames']):
   if '/recut/new/'in x['image']:assert rel(src)in refs and rel(sheet)in refs and sha(x['image'])!=sha(y['image'])
   else:assert sha(x['image'])==sha(y['image'])
 print(n,len(seen['images']),'checked')
if __name__=='__main__':
 for num in sys.argv[1:]:
  n=int(num);build8(n);qc(n);audit(n)
