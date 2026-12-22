from boards9 import *
import copy,shutil,uuid
from scan9 import take
bs=ep.parents[1]/'2_世界观人设'/'_internal'
def directory(k):return pg/('ep02_recut_v3' if k==2 else 'ep02_market_recut')
def link(f):return '/episode-preview?path='+rel(f)
def atomic(p,v,original=None):
 t=p.with_suffix('.tmp.'+uuid.uuid4().hex);t.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 if original is not None:assert p.read_bytes()==original
 t.replace(p)
def build(k):
 rec=read(rd/'decode.json');media='episode'if k==2 else 'market';assert rec['tail']==sha(rd/'newback.mp4') and rec['board']==sha(pg/'ep02_arc_v3/audio_preview.json')
 src=rd/(media+'.mp4');sig=rec[media]['sha'];assert sig==sha(src)
 dst=directory(k);td=dst/'_internal/frames';td.mkdir(exist_ok=True,parents=True)
 f=dst/(dst.name+'_'+sig[:9]+'.mp4')
 if not f.exists():shutil.copy2(src,f)
 assert sha(f)==sig
 first=q['frames']/24
 chapters=copy.deepcopy(q['chapters']);items=copy.deepcopy(q['items']);title='第 2 集 · 我也会去'
 notes=[dict(title='剪辑复看',items=['S8 井边听说小虎求药。S16 婶婶的闪回接到河面，逍遥说出自己的承诺。','S16 摊主先报价，再收钱。称苹果、连袋提起和回话分开剪。'])]
 links=[dict(label='只看前十场动态版' if k==2 else '接着看新版整集',href=link(directory(3-k))),dict(label='对照新版故事板',href=link(pg/'ep02_arc_v3')+'&audio=1')]
 if k==2:
  labels=['S19 第 2–4 镜，铁臂神鹰讲述御封名号。','S20 第 5 镜，渔翁说起仙灵岛。']
  for x in read(rd/'tail.json')['inserts']:
   if not x['voiced']:labels.append(x['chapter'].upper()+' 第 1 镜，'+x['text'])
  notes.insert(0,dict(title='以下对白暂用字幕',items=labels))
  notes.append(dict(title='后六场审看重点',items=['S18 码头问虾。S19 河边认出旧捕快。S20 张四说完再切到岸边。','S21 交钱、拿刀、佩刀出门。S22 香兰报急，逍遥奔回客栈。']))
  links.append(dict(label='对照旧版剪辑',href=link(pg/'ep02_arc_v2')))
  tag='新版分集 · 前 5 分 06 秒为动态成片，S17–22 为有声故事板，部分对白暂用字幕。'
  for c in v3['chapters'][10:]:chapters.append(dict(c,t=first+round((c['t']-off)*24)/24))
  for key,x in spec.items():
   a=first+round(24*(x['t']-off))/24;end=first+round(24*(x['end']-off))/24;detail=x['detail'];subtitle=x.get('subtitle','');name=x['title'];photo=(a+end)/2
   if key in ('s18_st1','s19_st1'):
    z=next(z for z in newlines if z['chapter']==x['chapter']);subtitle='李逍遥：'+z['text']
    detail=('看见船靠岸，逍遥先向张四打听虾。'if key=='s18_st1'else '门敞着，逍遥认出供桌边的老捕快，停下了脚。')
    name='st1 · '+('问虾'if key=='s18_st1'else '认出老捕快')
   if key=='s20_st3':detail='张四留在画面里，朝水面望去，盼着今天能打到鱼。';name='st3 · 张四的心愿'
   if key=='s21_st3':photo=a+1.92
   if key=='s21_st4':photo=a+.6
   if key=='s18_st16':photo=end-1.7
   if key=='s19_st11':photo=a+5
   if key=='s17_st1':detail='沿河去码头，路过老苏的酱摊。'
   t=x['chapter'].upper()+' · '+name
   items.append(dict(shot=key,chapter=x['chapter'],t=a,end=end,title=t,photoAt=photo,detail=detail,note=detail,subtitle=subtitle,flag='pending',badge='%.2f 秒'%(end-a)))
 else:
  title+=' · 动态剪辑';tag='S7–16 · 720p · 从灶间领钱到河边立誓。新版整集另含 S17–22 的有声分镜。'
  links.append(dict(label='对照前十场原剪辑',href=link(pg/'ep02_market_cut')))
 dur=rec[media]['duration'];assert abs(items[-1]['end']-dur)<.001 and len(set(i['shot']for i in items))==len(items)
 assert all(abs(x['end']-y['t'])<.002 for x,y in zip(items,items[1:]))
 assert all(abs(c['t']-next(i['t']for i in items if i['chapter']==c['id']))<.002 for c in chapters)
 cap=cv2.VideoCapture(str(f));assert cap.isOpened()and abs(cap.get(7)-dur*24)<1;cap.release()
 for j in range(0,len(items),30):
  subset=items[j:j+30];photos=take(f,[round(i['photoAt']*24)for i in subset])
  for i in subset:
   frame=photos[round(i['photoAt']*24)]
   z=td/(i['shot']+'_'+sig[:6]+'.webp')
   assert cv2.imwrite(str(z),cv2.resize(frame,(512,288),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,89])
   i['image']=rel(z)
  del photos
 doc=dict(title=title,lang='zh',version=dst.name,part='ep02',video=rel(f),sha256=sig,duration=dur,tagline=tag,chapters=chapters,items=items,links=links,notes=notes)
 atomic(dst/'preview.json',doc)
 print('ready',rel(dst),len(chapters),len(items),sig[:12],flush=True)
def nav():
 for path in (bs/'review_navigation.json',bs/'continuity.json'):
  original=path.read_bytes();d=json.loads(original.decode('utf-8-sig'));prev=d['sceneCuts']
  ids=['s7-s22','s7-s16'];current=[j for j in prev if j['id']in ids];idx=min(i for i,j in enumerate(prev)if j['id']in ids)
  for j in current:assert j['path'].split('/')[-1]in ['ep02_arc_v2','ep02_market_cut',directory(1).name,directory(2).name],j
  base=[j for j in prev if j['id']not in ids]
  new=[dict(id=ids[2-k],title='第 2 集 · '+('我也会去 · 新分集审看' if k==2 else 'S7–16 动态剪辑'),part='ep02',path=rel(directory(k)))for k in (2,1)]
  d['sceneCuts']=base[:idx]+new+base[idx:]
  assert len(set(z['path']for z in d['sceneCuts']))==len(d['sceneCuts'])
  back=rd/'before'/('nav_'+sha(path)[:7]+'_'+path.name);back.parent.mkdir(exist_ok=True)
  if not back.exists():back.write_bytes(original)
  if prev!=d['sceneCuts']:atomic(path,d,original)
  print(path.name,'ok',flush=True)
if __name__=='__main__':
 for k in [2,1]:build(k)
 if 'nav'in sys.argv:nav()
