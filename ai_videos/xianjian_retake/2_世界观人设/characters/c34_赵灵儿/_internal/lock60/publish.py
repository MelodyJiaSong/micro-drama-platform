from promote import *
from urllib.parse import quote
import io,csv
def new(n):return board(n,5)
def stamp(f):return int(Path(f).stat().st_mtime*1000)
def labelled(f,label):return dict(path=rel(f),name=label,role='赵灵儿 · 选角定版',mtime=stamp(f))
host='http://127.0.0.1:8766'
def media(f):return host+'/api/media?path='+quote(rel(f))
def link(n):return '/episode-preview?path='+rel(new(n))+'&audio=1'
def gallery():
 dest=new(7)/'cast_v5.zip';dest.parent.mkdir(exist_ok=True,parents=True)
 def render(text,web):
  text=text.replace('_arc_v4&audio','_arc_v5&audio')
  q=text.index('<article id="c34"');b=text.index('</article>',q)
  row=text[q:b];origin=media(selected)if web else 'c34/ZL60.png'
  row=row.replace('C34　','C34　ZL60 · 定版').replace('单独看视频','旧版 ZL10 试镜').replace('试镜原声','旧版试镜原声')
  row=row[:row.index('<video')]+f'<a target="_blank" href="{origin}"><img style="aspect-ratio:1" alt="ZL60 定版表情" src="{origin}"></a>'
  if web:row=row.replace(media(c/(role+'_turntable.mp4')),media(w.parent/'recast_ZL10/c34_ZL10_turntable.mp4'))
  return text[:q]+row+text[b:]
 old=board(7)/'cast_v4.zip'
 with zipfile.ZipFile(old)as zi,zipfile.ZipFile(dest,'w')as zo:
  for f in zi.namelist():
   if f=='index.html':zo.writestr(f,render(zi.read(f).decode('utf8'),False).encode('utf8'))
   elif f.startswith('c34/')and f.endswith('.png'):zo.write(views/Path(f).name,f)
   elif f.startswith('c34/')and f.endswith('.mp4'):zo.write(w.parent/'recast_ZL10/c34_ZL10_turntable.mp4',f)
   else:zo.writestr(f,zi.read(f))
  zo.write(selected,'c34/ZL60.png')
 with zipfile.ZipFile(dest)as z:assert z.testzip()==None and z.read('c34/'+sheet.name)==sheet.read_bytes()
 backup(castweb);(w/'cast.html').write_text(render((w/'before'/castweb.relative_to(d)).read_text(encoding='utf8'),True),encoding='utf8')
 print('gallery',dest.stat().st_size)
def maps():
 img={rows[i]['image']:i for i in chosen};orig={rows[i]['orig']:i for i in chosen if rows[i]['orig']}
 return img,orig
def update(m,n=0):
 img,orig=maps()
 changed=[];used=[]
 for r in m['items']:
  touched=False
  for fr in r['frames']:
   k=img.get(fr['image'],orig.get(fr.get('original')))
   if k is not None:
    f=get(k);assert f.exists(),f
    touched=True;changed.append(k);used.append([r['chapter'],r['shot'],fr['t'],k])
    fr.update(image=rel(f),original=rel(f),referenceUse='review-only')
   elif n and fr['image'].startswith(rel(board(n))+'/'):
    dest=new(n)/Path(fr['image']).relative_to(rel(board(n)))
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.exists():shutil.copyfile(fr['image'],dest)
    fr['image']=rel(dest)
  r['image']=r['frames'][0]['image']
  packs=r.setdefault('referencePacks',[])
  linked=False
  for pack in packs:
   for pic in pack['images']:
    path=pic['path']
    if path==rel(sheet):pic.update(mtime=stamp(sheet),name='赵灵儿 · ZL60');linked=True
    if path in img or path in orig:
     newpic=get(img.get(path,orig.get(path)));pic.update(path=rel(newpic),mtime=stamp(newpic))
  if touched or linked or 'c34' in r.get('speakers',[]):
   extra=[labelled(selected,'ZL60 · 定版四格')]
   if not linked:extra.insert(0,labelled(sheet,'赵灵儿 · 全身三视图'))
   for j,x in enumerate(extra):x['tag']=f'@图片{j+1}'
   packs.append(dict(kind='main',key='zl60_'+r['chapter']+'_'+r['shot'],label='灵儿定妆',images=extra))
  if not packs:r.pop('referencePacks',None)
 if n:save(w/f'uses{n}.json',used)
 return changed
def build(n):
 old=board(n);dst=new(n);dst.mkdir(exist_ok=True,parents=True)
 m=read(old/'audio_preview.json')
 m['version']=dst.name;m['eyebrow']='仙剑奇侠传 · 故事板 v5'
 for r in m['navigation']:r['href']=r['href'].replace('_arc_v4','_arc_v5')
 changed=update(m,n)
 if changed:m['notes'][0]['items'].append('赵灵儿已选 ZL60。模型参考中可看定版表情与全身三视图。')
 assert set(changed)=={k for k in chosen if rows[k]['n']==n}
 audio=dst/'_internal/review.m4a';audio.parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(m['audio'],audio)
 assert sha(audio)==sha(m['audio']);m['audio']=rel(audio)
 for entry in m['downloads']:
  if entry['file']=='art_v3.zip':shutil.copyfile(old/entry['file'],dst/entry['file'])
  elif entry['file']=='cast_v4.zip':entry['file']='cast_v5.zip'
  else:
   fname=entry['file'];mapping={}
   with zipfile.ZipFile(old/fname)as zi,zipfile.ZipFile(dst/fname,'w')as zo:
    shots=list(csv.reader(io.StringIO(zi.read('shots.csv').decode('utf-8-sig'))))
    allpics=[f for item in m['items'] for f in item['frames']]
    assert len(shots)==len(allpics)+1
    for line,fr in zip(shots[1:],allpics):
     assert abs(float(line[2])-fr['t'])<.002
     path=Path(fr['image']);line[4]=Path(line[4]).with_suffix(path.suffix).as_posix()
     zo.write(path,line[4]);mapping[line[4]]=path
    for k in zi.namelist():
     if k.startswith('assets/')and 'c34_'not in k:zo.writestr(k,zi.read(k))
    if changed:
     zo.write(sheet,'assets/'+sheet.name);zo.write(selected,'assets/ZL60.png')
    s=io.StringIO();csv.writer(s).writerows(shots);zo.writestr('shots.csv',s.getvalue().encode('utf-8-sig'))
   with zipfile.ZipFile(dst/fname)as z:
    assert z.testzip() is None
    assert all(z.read(k)==f.read_bytes() for k,f in mapping.items())
 save(dst/'audio_preview.json',m)
 print('EP',n,'changes',len(changed),'unique',len(set(changed)),flush=True)
if __name__=='__main__':
 for x in sys.argv[1:]:
  if x=='cast':gallery()
  else:build(int(x))
