from cutlib import *
from functools import lru_cache
def previous(f):return read(park(f/'audio_preview.json'))
dest=d/'pages';dest.mkdir(exist_ok=True)
navitems={v['id']:root/v['path']for v in read(nav)['scenePreviews']}
names={i['name']:i for g in read(cc)['groups'][:2]+[read(cc)['groups'][17]]for i in g['cards']}
bs=drama/'2_世界观人设'
def still(f):return dict(path=rel(f),mtime=int(f.stat().st_mtime*1000))
def image(q):
 path=root/q['path'];assert path.is_file(),path
 return dict(q,**still(path))
@lru_cache(None)
def packpics(key):
 seq=key.split('_');p=ep/'scenes'/seq[1]/('groups'if seq[2].startswith('g')else 'shots')/seq[2]/'资料包'
 m=read(p/'manifest.json')
 assert not reference_use.inspect_pack(root,ep,p,m),key
 return [image(dict(tag=r['tag'],role=r['role'],name=r['key'].split('_',1)[-1],path=rel(p/r['upload'])))for r in m['refs']if r['kind']=='image']
def pack_for(i):
 for k in i['referencePacks']:
  k.update(images=packpics(k['key']),label=k.get('label') or ('主镜参考'if k['kind']=='main'else '补镜参考'))
def proposed(item):
 sid=item['chapter'];sb=book['scenes'][int(sid[1:])-1];k=next(x for x in sb['shots']if x['id']==item['shot'])
 bg=next((bs/'background/yuhang').glob(k['background']+'_*'))
 pics=[]
 def add(f,n,role):pics.append(image(dict(tag='@图片'+str(len(pics)+1),name=n,path=rel(f),role=role)))
 add(bg/(bg.name+'.png'),bg.name.split('_')[-1],'场景')
 for n in k['cast']:
  if n in ['鱼贩','买鱼妇人']:
   char=next((bs/'characters').glob('*_'+n));f=char/'views'/(char.name+'_views.png')
   if f.exists():add(f,n,'市集远景群演')
  else:
   card=names[n]
   for r in card['images'][:2 if n=='李逍遥'else 1]:add(root/r['path'],n,'人物定妆')
 if sid=='s7' and '李逍遥'in k['cast']:add(root/names['白色店巾']['images'][0]['path'],'白色店巾','道具')
 item['referencePacks']=[dict(key=k['key'],kind='main',label='候选参考 · 未提交',images=pics)]
 item['note']=item['detail']+'｜旧分镜只看走位，造型以人物卡为准。'
def cutstory(n):
 f=entry if n==1 else src2
 base=previous(f);q=read(d/([None,name1,name2][n]+'.json'))
 ma=q['items'];keys=[i['shot']for i in base['items']]
 if n==2:base['items']=page(src2)['items']
 snap={}
 for m in ma:
  if m['shot']in keys:idx=m['shot'];snap[idx]=[]
  snap[idx].append(m)
 assert list(snap)==keys
 for i in base['items']:
  marks=snap[i['shot']];a=marks[0];b=marks[-1]
  i.update(t=a['t'],end=b['end'],image=a['image'],frames=[dict(image=v['image'],original=v['image'],referenceUse='review-only',t=v['t'])for v in marks],badge='%.2f 秒'%(b['end']-a['t']))
  if n==2:
   i.update(title=a['title'].split(' · ',1)[1],detail=a['detail'])
   for p in i['referencePacks']:p['label']='实传参考'
  pack_for(i)
  i.update(note=i['detail']+'｜截图只用于审看。')
  for k,t0 in ({'st10':69.88,'st14':94.38}if n==1 else {'st11':b['end']-1.67,'st17':a['t']+1.69}).items():
   if k!=i['shot']:continue
   out=ep/'previews'/q['version']/'_internal/frames'/(k+'_detail.webp')
   ffcmd('-y','-ss',t0,'-i',root/q['video'],'-frames:v','1','-quality',93,out)
   if k=='st17':
    i['frames'][0]['t']=a['t']+2.74
    i['frames'].insert(0,dict(t=a['t'],image=rel(out),original=rel(out),referenceUse='review-only'));i['image']=rel(out)
   else:i['frames'].append(dict(t=t0,image=rel(out),original=rel(out),referenceUse='review-only'))
 subs=read(d/f'edit{n}/edl.json')['subs'];assert len(subs)==len(base['cues'])
 for line,(l,r,x) in zip(base['cues'],subs):line.update(t=l,end=r,text=x)
 for item in base['items']:item['subtitle']='　'.join(q['who']+'：'+q['text'] for q in base['cues']if q['shot']==item['shot'])
 base['duration']=q['duration']
 base['title']=['','S1 · 木头剑 · 追影与梦醒','S2 · 五百文 · 客栈来客'][n]
 base['audio']=rel(f/'_internal/inn_v2.m4a')
 ffcmd('-y','-i',root/q['video'],'-vn','-c:a','copy',root/base['audio'])
 return base
def shift(page,delta):
 for k in ('items','cues','chapters'):
  for i in page[k]:
   for r in [i,*i.get('frames',[])]:
    for a in ('t','end'):
     if a in r:r[a]=round(r[a]+delta,6)
 return page
def section(q,first,last):
 q=copy.deepcopy(q)
 for k in ['items','cues','chapters']:q[k]=[j for j in q[k]if first<=int(j.get('chapter',j.get('id'))[1:])<=last]
 shift(q,-q['chapters'][0]['t']);q['duration']=q['items'][-1]['end']
 return q
def norm(q,f,descr):
 q['tagline']=descr
 q['notes']=[dict(title='预览与参考',items=['故事板图片仅供看戏和核对走位，不会当作人物参考上传。','第一集按资料包展示。第二集为候选参考，尚未提交拍摄。'])]
 q['navigation']=[dict(x,label=x['label'].replace('X48 ·','X48 B ·'))for x in q.get('navigation',[])]
 q['version']=f.name+'_inn2'
 for i in q['items']:
  for frame in i['frames']:frame['referenceUse']='review-only'
  assert abs(i['frames'][0]['t']-i['t'])<.01 and all(i['t']-.0001<=v['t']<i['end'] and(root/v['image']).is_file()for v in i['frames']),(i['chapter'],i['shot'])
  assert all(p['images']for p in i['referencePacks'])
 assert all(abs(x['end']-y['t'])<.006 for x,y in zip(q['items'],q['items'][1:]+[dict(t=q['duration'])]))
 assert all(-.0001<=c['t']<c['end']<=q['duration']+.002 for c in q['cues'])
 assert abs(float(probe(root/q['audio'])['streams'][0]['duration'])-q['duration'])<.065,(f,q['duration'])
 if f in [entry,src2,src01,src02]:
  q['downloads']=([q['downloads'][0]]if f==entry else [])+[dict(label='下载双版预览与字幕',file='review_inn2.zip')]
 save(dest/(f.name+'.json'),q)
 print(f.name,len(q['items']),len(q['cues']),round(q['duration'],3),flush=True)
def make2():
 q=previous(src02)
 for i in q['items']:proposed(i)
 sound=root/q['audio'];q['audio']=rel(src02/'_internal/inn_v2.m4a')
 ffcmd('-y','-i',sound,'-af','aresample=48000,alimiter=limit=.89:level=0:latency=1','-t',q['duration'],'-c:a','aac','-b:a','224k',root/q['audio'])
 norm(q,src02,'井边听来一件稀奇事。逍遥一路不以为意，直到有人提起婶婶。｜候选参考 · 未提交')
 split(q,7,16)
def split(q,x,y):
 for j in range(x,y+1):
  f=navitems['s'+str(j)];p=previous(f);sub=section(q,j,j)
  for k in ['items','cues','chapters','duration']:p[k]=sub[k]
  p['audio']=rel(f/'_internal/inn_v2.m4a');(root/p['audio']).parent.mkdir(exist_ok=True)
  off=next(c['t']for c in q['chapters']if c['id']=='s'+str(j))
  ffcmd('-y','-ss',off,'-i',root/q['audio'],'-t',p['duration'],'-c:a','aac','-b:a','192k',root/p['audio'])
  norm(p,f,'故事板与参考图可切换。'+('候选造型，尚未送拍。' if j>6 else '人物服饰与道具按当前资料包。'))
def make1():
 first=cutstory(1);second=cutstory(2)
 norm(first,entry,'梦话稍快，起跑用低弦和风声。两次理衣的收手动作单独留帧。')
 norm(second,src2,'刚得了赏钱，婶婶就喊他去赶人。')
 q=previous(src01);offset=q['chapters'][2]['t'];tail=section(q,3,6)
 for i in tail['items']:pack_for(i)
 for index,src in enumerate((first,second,tail)):
  h=0 if index==0 else q['duration']
  t0=shift(copy.deepcopy(src),h)
  for k in ('cues','chapters','items'):q[k]=([]if not index else q[k])+t0[k]
  q['duration']=h+src['duration']
 path=src01/'_internal/inn_v2.m4a'
 ffcmd('-y','-i',root/first['audio'],'-i',root/second['audio'],'-ss',offset,'-i',root/q['audio'],'-filter_complex',''.join(f'[{n}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=duration={v["duration"]},asetpts=PTS-STARTPTS[a{n}];'for n,v in enumerate((first,second,tail)))+'[a0][a1][a2]concat=n=3:v=0:a=1[out]','-map','[out]','-c:a','aac','-b:a','224k',path)
 q['audio']=rel(path)
 norm(q,src01,'前两场按新剪辑取帧和对白，第三至六场保留故事板临时音轨。')
 split(q,3,6)
if __name__=='__main__':
 if '1'in sys.argv:make1()
 if '2'in sys.argv:make2()
