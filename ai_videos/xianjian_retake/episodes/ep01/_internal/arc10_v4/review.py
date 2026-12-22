from gallery import *
from mix import cases,take
from zipfile import ZipFile,ZIP_STORED
import csv,io,collections
roles={i['id']:i for i in read(w/'cast.json')}
larger=read(w/'larger.json')if (w/'larger.json').exists()else {}
inserts={2:[51.08,64.83,101,108.92,206.96,299.38,352.29,446.29,461.17],3:[192.62],4:[7.08,117.33]}
spatial={49:60,50:57,51:57,52:6,53:67,54:67,55:67,56:67,57:68,58:68,59:68,60:9,61:12,62:46,63:14,64:5,65:40,66:40,67:40,68:23,69:61,70:80,71:66,72:66,73:66,74:80,75:23,76:6,77:6,78:6,79:5,80:1,81:5,82:6,83:6,84:1,85:6,86:14,87:23,**dict.fromkeys(range(88,96),69),**dict.fromkeys(range(96,106),70),**dict.fromkeys(range(106,110),71),110:70,**dict.fromkeys(range(111,116),72),118:73}
def ref(f,name,role):
 return dict(path=rel(f),name=name,role=role,mtime=int(f.stat().st_mtime*1000))
def update(n,redo=False):
 old=p/f'ep{n:02}_arc_v3'
 dst=board(n);dst.mkdir(exist_ok=True)
 frames=dst/'_internal/frames';frames.mkdir(exist_ok=True,parents=True)
 a=read(old/'audio_preview.json')
 a['version']=dst.name
 a['eyebrow']='仙剑奇侠传 · 故事板 v4'
 for nav in a['navigation']:nav['href']=nav['href'].replace('_arc_v3','_arc_v4')
 byshot=collections.defaultdict(list)
 for k,g,i,j,r,line in cueinfo(n):
  if i:
   cue=a['cues'][j]
   cue['who']=cue['who'].replace('（暂用字幕）','')
   cue['castId']='c'+str(i)
   byshot[(r['chapter'],r['shot'])].append(i)
   if k in cases:cue['voice']=k
 sections=[];changed=[];seen=set();upgrades=[]
 for item in a['items']:
  g=int(item['chapter'][1:]);tag=f"G{g:03}_{item['shot']}"
  for idx,fr in enumerate(item['frames']):
   oldpic=Path(fr['image']);name=oldpic.stem
   target=None
   if g>=48:
    target=w/'redrawn'/oldpic.name
    if not target.exists():target=w/'inserts'/oldpic.name
   if n in inserts:
    for j,t in enumerate(inserts[n]):
     if abs(fr['t']-t)<.022:
      target=w/'inserts'/('b'+str({2:1,3:10,4:11}[n]+j)+'.png')
   if target:
    assert target.exists(),target
    path=frames/target.name
    if not path.exists() or sha(path)!=sha(target):shutil.copyfile(target,path)
    changed.append([tag,fr['image'],rel(path)])
    fr.update(image=rel(path),referenceUse='review-only')
   elif fr['image']in larger and larger[fr['image']].get('image'):
    orig=larger[fr['image']]
    assert orig['original']==fr['original']
    source=root/orig['image']
    path=frames/source.name
    if not path.exists() or sha(path)!=sha(source):shutil.copyfile(source,path)
    upgrades.append([tag,fr['image'],rel(path),orig['size']])
    fr['image']=rel(path)
  if n==4 and item['chapter']=='s47' and item['shot']=='st3':
   item['frames'].pop(0);item['frames'][0]['t']=item['t']
  if n==4 and item['chapter']=='s44' and item['shot']=='st3':
   item['frames'][1]['t']=item['t']+1.33
  item['image']=item['frames'][0]['image']
  if Path(item['image']).stem=='b899':item['note']=item['detail']='剑从月如手中脱落。两人交手略去，只留同一片林地里的胜负。'
  speakers=list(dict.fromkeys(byshot[(item['chapter'],item['shot'])]))
  item['speakers']=['c'+str(i) for i in speakers]
  packs=item.get('referencePacks',[])
  if g>=48:
   for q in packs:
    q['key']=q['key'].replace('v3_','v4_')
    q['label']='场景与道具'
    q['images']=[pic for pic in q['images']if '/characters/'not in pic['path'] and '/background/'not in pic['path']]
    bg=spatial.get(g)
    if bg:
     for f in chars.parent.glob(f'background/yuhang/bg{bg}_*/bg{bg}_*.png'):
      q['images'].insert(0,ref(f,f.stem.split('_',1)[1],'空间参考'));break
    for j,pic in enumerate(q['images'],1):pic['tag']='@图片'+str(j)
   packs=[q for q in packs if q['images']]
  if speakers:
   images=[dict(ref(views(i),roles[i]['name'],'台词人物 · 全身三视图'),tag='@图片'+str(j))for j,i in enumerate(speakers,1)]
   packs.insert(0,dict(key='speaker_'+tag,kind='main',label='说话人物',images=images))
  if not packs:
   packs=[dict(key='still_'+tag,kind='main',label='构图',images=[dict(ref(Path(item['image']),item['title'],'审看用'),tag='@图片1')])]
  item['referencePacks']=packs
  for j,fr in enumerate(item['frames']):
   asset=Path(fr['image']);key=f'boards/{tag}_{j+1:02}'+asset.suffix
   sections.append([tag,item['title'],round(fr['t'],3),round(item['frames'][j+1]['t'] if j+1<len(item['frames'])else item['end'],3),key,item.get('subtitle',''),'、'.join(roles[t]['name']for t in speakers),asset])
 a['downloads']=[]
 if n>=2:
  dest=dst/f'ep{n:02}_boards.zip'
  if redo or not dest.exists():
   with ZipFile(dest,'w',ZIP_STORED)as z:
    io1=io.StringIO();writer=csv.writer(io1);writer.writerow(['镜号','镜名','入点秒','出点秒','文件','字幕','台词人物'])
    for *cols,f in sections:
     z.write(f,cols[4]);writer.writerow(cols)
    for item in a['items']:
     for q in item['referencePacks']:
      for r in q['images']:
       f=Path(r['path'])
       if f.name not in seen and (f.parent.name=='arc_v3_assets'or (f.stem.endswith('_views')and '/characters/'in f.as_posix())):
        z.write(f,'assets/'+f.name);seen.add(f.name)
    z.writestr('shots.csv',io1.getvalue().encode('utf-8-sig'))
  a['downloads'].append(dict(label='分镜与资产',file=dest.name))
 if n==7:
  if not (dst/'art_v3.zip').exists():shutil.copyfile(old/'art_v3.zip',dst/'art_v3.zip')
  a['downloads']+=[dict(label='道具与实机考据',file='art_v3.zip'),dict(label='全剧人物试镜',file='cast_v4.zip')]
 voice=dst/'_internal/review.m4a'
 a['audio']=rel(voice)
 a['notes']=[dict(title='分集审看',items=[a['tagline'],'人物原声与预览配音可能有音色差别。点“模型参考”核对台词人物全身图。'])]
 save(w/f'layout{n}.json',a)
 save(w/f'changed{n}.json',changed)
 save(w/f'larger{n}.json',upgrades)
 if voice.exists() and (w/f'mix{n}.json').exists() and sha(voice)==read(w/f'mix{n}.json')['output']:
  assert set(r['voice']for r in a['cues']if r.get('voice'))==set(read(w/f'mix{n}.json')['takes'])
  save(dst/'audio_preview.json',a)
 print(n,len(changed),len(sections),voice.exists(),flush=True)
if __name__=='__main__':
 for n in range(1,11):update(n,'redo'in sys.argv)
