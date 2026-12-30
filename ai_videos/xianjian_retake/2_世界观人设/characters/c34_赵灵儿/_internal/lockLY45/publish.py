from role import *
def table():
 flat=[f for n in range(1,11)for r in read(old(n)/'audio_preview.json')['items'] for f in r['frames']]
 by={}
 for k in chosen:
  for s in [rows[k]['image'],rows[k]['orig'],rel(before(k)),flat[k]['image'],flat[k].get('original'),rel(get(k))]:
   if s:by[s]=k
 return by
lookup=table()
def canonical(path):
 if path in lookup:return lookup[path]
 if isinstance(path,str) and '_arc_v' in path:return lookup.get(path.replace('_arc_v6','_arc_v4'))
def label(f,name,i):
 return dict(path=rel(f),tag='@图片'+str(i),name=name,role='赵灵儿 · 定妆',mtime=stamp(f))
def upgrade(m,n=0):
 used=[];refs=0
 for r in m['items']:
  touched=False
  for fr in r['frames']:
   k=canonical(fr['image']) or (None if n else canonical(fr.get('original')))
   if k:
    assert get(k).is_file(),k
    fr.update(image=rel(get(k)),original=rel(get(k)),referenceUse='review-only')
    touched=True;used.append([r['chapter'],r['shot'],fr['t'],k])
   elif n and fr['image'].startswith(rel(old(n))+'/'):
    f=Path(fr['image']).resolve();dest=new(n)/f.relative_to(old(n))
    if not dest.exists():dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(f,dest)
    assert sha(f)==sha(dest)
    fr['image']=rel(dest)
  r['image']=r['frames'][0]['image']
  packs=[];linked=False;has_sheet=False
  for pack in r.get('referencePacks',[]):
   if pack.get('key','').lower().startswith(('zl60_','zl75_','ly45_')):
    linked=True;continue
   for pic in pack['images']:
    path=pic['path'];k=canonical(path)
    if k:
     f=get(k);pic.update(path=rel(f),mtime=stamp(f));linked=True
    elif path==rel(sheet):
     pic.update(mtime=stamp(sheet),name='赵灵儿 · LY45 全身三视图');linked=True;has_sheet=True
    elif 'ZL75.png' in path or 'ZL60.png' in path:pic.update(path=rel(src),mtime=stamp(src),name='赵灵儿 · LY45 正面与双侧面');linked=True
   packs.append(pack)
  if touched or linked or 'c34' in r.get('speakers',[]):
   refs+=1
   extra=[label(src,'LY45 · 正脸与侧脸',1)]
   if not has_sheet:extra.append(label(sheet,'LY45 · 全身正侧背',2))
   packs.append(dict(kind='main',key='ly45_'+r['chapter']+'_'+r['shot'],label='灵儿定妆',images=extra))
  if packs:r['referencePacks']=packs
 for x in m.get('navigation',[]):x['href']=x['href'].replace('_arc_v6','_arc_v7');x['label']=x.get('label','').replace('ZL75','LY45')
 if n:
  m.update(version=new(n).name,eyebrow='仙剑奇侠传 · 故事板 v7')
  for note in m['notes']:
   note['items']=[q.replace('赵灵儿采用 ZL75 原照。模型参考可查看定妆原照与试镜全身三视图。','赵灵儿采用 LY45 正面与双侧面定妆照。模型参考可查看脸部与全身三视图。') if isinstance(q,str)else q for q in note['items']]
  save(w/f'uses{n}.json',used)
 else:m['eyebrow']=m.get('eyebrow','').replace('ZL75','LY45')
 for s in ['lock75/','ZL75','zl75_','/z75_','lock60/','ZL60','zl60_','/z60_']:assert s not in str(m),(s,n,str(m)[str(m).index(s)-38:str(m).index(s)+45])
 return used,refs
def gallery():
 dest=new(7)/'cast_v7.zip'
 with zipfile.ZipFile(old(7)/'cast_v6.zip')as zi,zipfile.ZipFile(dest,'w')as zo:
  for f in zi.namelist():
   if f=='index.html':zo.writestr(f,article(zi.read(f).decode('utf8'),False).encode('utf8'))
   elif not f.startswith('c34/'):zo.writestr(f,zi.read(f))
  for f in [sheet,view('front'),view('side'),view('back'),movie,src,portrait]:zo.write(f,'c34/'+f.name)
 with zipfile.ZipFile(dest)as z:
  assert z.testzip() is None and z.read('c34/'+sheet.name)==sheet.read_bytes() and z.read('c34/'+movie.name)==movie.read_bytes()
  assert 'ZL60' not in z.read('index.html').decode('utf8')
def build(n):
 dst=new(n);dst.mkdir(exist_ok=True,parents=True)
 m=read(old(n)/'audio_preview.json')
 uses,refs=upgrade(m,n)
 assert {k[3]for k in uses}=={k[3] for k in read(prev/f'uses{n}.json')}|({471}if n==4 else set())
 audio=dst/'_internal/review.m4a';audio.parent.mkdir(exist_ok=True,parents=True)
 if not audio.exists():shutil.copyfile(m['audio'],audio)
 assert sha(audio)==sha(m['audio']);m['audio']=rel(audio)
 for entry in m['downloads']:
  fname=entry['file']
  if fname=='art_v3.zip':
   if not (dst/fname).exists():shutil.copyfile(old(n)/fname,dst/fname)
   assert sha(dst/fname)==sha(old(n)/fname)
  elif fname=='cast_v6.zip':
   entry['file']='cast_v7.zip';gallery()
  else:
   mapping={}
   with zipfile.ZipFile(old(n)/fname)as zi,zipfile.ZipFile(dst/fname,'w')as zo:
    shots=list(csv.reader(io.StringIO(zi.read('shots.csv').decode('utf-8-sig'))))
    pics=[f for r in m['items']for f in r['frames']]
    assert len(shots)==len(pics)+1
    for line,fr in zip(shots[1:],pics):
     assert abs(float(line[2])-fr['t'])<.002
     path=Path(fr['image']);line[4]=Path(line[4]).with_suffix(path.suffix).as_posix()
     zo.write(path,line[4]);mapping[line[4]]=path
    for k in zi.namelist():
     if k.startswith('assets/')and 'c34_'not in k and 'ZL75'not in k and 'ZL60'not in k:zo.writestr(k,zi.read(k))
    if refs:zo.write(sheet,'assets/'+sheet.name);zo.write(src,'assets/LY45.png')
    s=io.StringIO();csv.writer(s).writerows(shots);zo.writestr('shots.csv',s.getvalue().encode('utf-8-sig'))
   with zipfile.ZipFile(dst/fname)as z:
    assert z.testzip() is None
    assert all(z.read(k)==f.read_bytes() for k,f in mapping.items())
    assert not any('ZL75' in k for k in z.namelist())
 save(dst/'audio_preview.json',m)
 print('EP',n,'changes',len(uses),'refs',refs,flush=True)
if __name__=='__main__':
 for x in sys.argv[1:]:build(int(x))


