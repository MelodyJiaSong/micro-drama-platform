from cut8 import *
from updatecard import direct
def reserve(f):
 g=v8/'prior'/f.relative_to(show)
 if f.exists() and not g.exists():g.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,g)
def pages():
 for n in [3,4]:audit(n)
 affected={}
 def reg(m):
  for k in indices:
   f=revised(k);assert f==frame(k)
   m['review'][sha(f)]=rel(f)
 for f in [sb,cc,nav,ep/'_internal/reference_use.json',castweb]:reserve(f)
 updateobj(ep/'_internal/reference_use.json',reg)
 for path in read(w/'other.json'):
  f=root/path;reserve(f);d=read(f);old_content=copy.deepcopy(d)
  convert(d)
  if d!=old_content:
   assert d['audio']==old_content['audio']and d['cues']==old_content['cues']
   assert read(f)==old_content
   commit(f,d);affected[path]=str(d).count('/recut/new/')
 for f in [sb,cc]:updateobj(f,convert)
 def navigate(d):
  convert(d)
  for t in d['scenePreviews']+d['sceneCuts']:
   t['path']=replace8(t['path'])
   if t['path']==rel(dest(4)):t['title']='第 4 集 · 既不回头 · LY45'
 updateobj(nav,navigate)
 for n in (2,5):
  f=new(n)/'audio_preview.json';reserve(f)
  def neighbors(obj):
   for t in obj['navigation']:t['href']=replace8(t['href'])
  updateobj(f,neighbors)
 for f in (ep/'README.md',li/(role+'.md'),castweb,show/'README.md'):
  reserve(f);s=replace8(f.read_text(encoding='utf8'))
  if f==ep/'README.md'and 'compare.html'not in s:
   s=s.replace('**故事板 v7 · 51 分 35 秒**','**十集故事板 · 51 分 35 秒**　[EP03、04 赵灵儿 v8 对照]('+direct+'compare.html) · 其余八集沿用 v7。',1)
  if f==show/'README.md':s=s.replace('十集故事板 v7','十集故事板 · EP03、04 更新至 v8',1)
  if f==li/(role+'.md') and 'compare.html'not in s:s=s.replace('## 分镜审看','## 分镜审看\n\n[EP03 和 EP04 · LY45 重绘对照]('+direct+'compare.html)')
  if s!=f.read_text(encoding='utf8'):put(f,s)
 save(v8/'affected.json',affected)
 print('secondary',len(affected))
def plan():
 touched=[]
 for (s,h),k in mapkey.items():
  if int(s[1:])<44 or k not in indices:continue
  j=indices[k];d=ep/'scenes'/s/'shots'/h/'planning';f=d/(h+'_first_frame.png');rf=d/'_internal/refs.json';pr=d/(h+'_first_frame_prompt.txt')
  assert rel(f)not in read(ep/'_internal/reference_use.json')['assets']
  assert sha(f)in [sha(get(k)),sha(frame(k))]
  for q in (f,rf,pr):reserve(q)
  promote(frame(k),f);save(rf,[dict(path=rel(q),sha256=sha(q))for q in refs8(j)])
  txt(pr,(v8/f'face{j}.txt').read_text(encoding='utf8')+'\n取第'+str(sets8[j][0].index(k)+1)+'格。仅供分镜审看。\n')
  touched.append(dict(shot=s+'_'+h,image=rel(f),sha256=sha(f)))
 for sc in scene_board.scenes(ep):
  if sc['id']in ('s44','s45','s46','s47'):
   for f in (ep/'scenes'/sc['id']/'board').glob('*'):
    if f.is_file():reserve(f)
   scene_board.build(ep,sc,True);assert not scene_board.stale(ep,sc)
 print('planning',len(touched));save(v8/'planning.json',touched)
def catalog():
 shelf.get=revised;shelf.new=dest;shelf.link=url
 for name in ('LY45-boards.zip','episodes.html'):reserve(stand/name)
 shelf.makepage()
 f=stand/'episodes.html'
 html=f.read_text(encoding='utf8').replace('故事板 v7','EP03、04 · LY45 v8').replace('<a href="#spring">','<a href="compare.html">新旧对照</a><a href="#spring">')
 txt(f,html);promote(f,vdir/'episodes.html')
 shelf.test()
 with zipfile.ZipFile(stand/'LY45-boards.zip')as z:
  for k in indices:
   assert z.read(f'EP{rows[k]["n"]:02}/LY45_{k}.png')==frame(k).read_bytes()
 print('catalog',len(indices))
if __name__=='__main__':
 for op in sys.argv[1:]:dict(pages=pages,plan=plan,catalog=catalog)[op]()
