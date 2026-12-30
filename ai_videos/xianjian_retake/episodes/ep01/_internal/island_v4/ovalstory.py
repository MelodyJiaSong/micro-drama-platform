from scout import *
from playwright.sync_api import sync_playwright
import zipfile,soundfile as sf
U=I/'oval6';J=U/'art';Z=E/'previews/ep03_grove_oval';Z.mkdir(exist_ok=True)
title='第 3 集 · 林战重排 · 椭圆分镜'
book=[
('leaves',0,305,370,173,'水声里有动静','左边是赶路的人。右近处一双红眼睛先动，石头上还藏着另一只。'),
('leaves',1,184,307,217,'一前一后','近的横在路中间，远的占了高处。只盯眼前这只，背后就会露空。'),
('leaves',2,147,401,316,'第一扑','近处那只离地。人第一次举刀挡住，另一只趁这个空当起跳。'),
('leaves',3,103,290,188,'隔一棵树','人让到树的左侧，第二扑落在另一边。树活着、立着，靠树干隔开它们。'),
('break',0,233,323,241,'分开打','树根挡住远处那只。趁近的还没站稳，先对付它。'),
('break',1,163,392,316,'第一只散开','近处只剩飞溅的碎叶，远处那只刚好转过身。'),
('break',2,181,345,296,'最后一次低扑','另一只从地面抢进来。人让过它，再转身还击。'),
('hush',0,272,357,195,'两堆落叶','等水洼重新平静。刚以为路通了，右边的石头后面又响了一声。'),
('break',3,321,385,200,'石头后面','更深的绿色先露出两只卷角。大妖卡住出口，中间仍隔着一段路。'),
('wind',0,144,358,231,'隔路一鞭','大妖没有靠近，藤梢已经够到人身前。挡住这一鞭才知道它能打多远。'),
('wind',1,254,383,207,'起风的那一侧','先动的是大妖脚边的叶子。空出的路中段留给一道竖直龙卷风，风从右向左逼近。'),
('hush',1,168,346,196,'被迫退回树边','风把人打退一次，泥上留下刮痕。风散了，大妖还守在原处。'),
('wind',2,209,398,282,'风停了，它却扑来','刚站稳，大妖整个越过山道。人横刀接住，冲势迫使双方靠近。'),
('wind',3,200,409,334,'最后一鞭','大妖落地甩藤，甲片翻开，露出根。挡过这一鞭，人才有机会反击。'),
('hush',2,247,375,268,'断根','这一刀砍中主根。卷叶垮进泥里，眼睛熄灭。'),
('hush',3,389,318,124,'路又通了','人沿原先的路继续往前，水声留在身后。这里只看见林路。')]
rec={1,4,9,11,14}
names=['双妖封路','借树解围','大妖起风','风后反击']
def compose():
 with sync_playwright()as pw:
  b=pw.chromium.launch(channel='chrome',headless=True)
  page=b.new_page(viewport={'width':1280,'height':720},device_scale_factor=1)
  index=[]
  for ix,(art,cell,x,y,h,label,desc)in enumerate(book,1):
   # The generated four-up artwork is printed through four 16:9 windows.
   src=J/(art+'.png');w0,h0=Image.open(src).size
   mx,my=w0/2,h0/2
   unit=min((mx-14)/16,(my-12)/9);s=80/unit
   vx=(cell%2+.5)*mx;vy=(cell//2+.5)*my
   l=640-s*vx;top=360-s*vy
   px=l+s*(x+cell%2*mx);py=top+s*(y+cell//2*my)
   w=h*s*.332;hh=h*s
   assert px-w/2>0 and py-hh>0 and py<720
   html=f"""<meta charset=utf-8><style>*{{padding:0;margin:0}}body{{overflow:hidden;width:1280px;height:720px;background:#172526}}img,i{{position:absolute}}img{{left:{l}px;top:{top}px;width:{w0*s}px;height:{h0*s}px}}i{{box-sizing:border-box;left:{px-w/2}px;top:{py-hh}px;width:{w}px;height:{hh}px;border-radius:50%;background:rgba(248,248,239,.91);border:2px solid #fffef5;outline:1px solid #13232380}}</style><img src="{src.as_uri()}"><i></i>"""
   doc=U/(f'layout{ix:02d}.html');doc.write_text(html,encoding='utf8');page.goto(doc.as_uri())
   assert page.locator('img').evaluate('e=>e.naturalWidth')==w0 and page.locator('i').count()==1
   output=Z/f'K{ix:02d}.png'
   page.screenshot(path=str(output))
   index.append(dict(id=f'K{ix:02}',image=rel(output),sha=sha(output),artwork=rel(src),cell=cell,ellipse=[px,py,w,hh],label=label,description=desc,candidate=ix in rec))
  wr(U/'index.json',index)
  rows=''.join(f'''<section><img src="{(R/r['image']).as_uri()}"><p><b>{r["id"]}</b>　{r["label"]}</p></section>'''for r in index)
  doc=U/'sheet.html'
  doc.write_text('<meta charset=utf-8><style>body{margin:0;padding:14px;background:#102321;color:#E8EEDF;display:grid;grid-template-columns:repeat(4,1fr);gap:12px;font:15px "Microsoft Yahei"}img{width:100%;display:block}p{margin:6px 0 0}b{color:#b1c7a6;font:15px monospace}</style>'+rows,encoding='utf8')
  page.set_viewport_size(dict(width=1360,height=60));page.goto(doc.as_uri());page.screenshot(path=str(U/'grid.jpg'),quality=94,full_page=True);b.close()
def publish():
 ix=rd(U/'index.json');assert len(ix)==16 and len({r['sha'] for r in ix})==16
 music=next(r for r in rd(I/'rim/score.json')['score']if r['n']==37);track=R/music['file'];assert sha(track)==music['sha']
 duration=sf.info(track).duration;step=duration/16
 items=[];chap=[];picks=[]
 for i,r in enumerate(ix):
  k=r['id'];p=R/r['image'];assert sha(p)==r['sha']
  u=i*step;sid='s'+str(32+i//8)+('a'if (i//4)%2==0 else 'b')
  if i%4==0:chap.append(dict(id=sid,t=u,title=names[i//4]))
  refs=[]
  if r['candidate']:
   picks.append(dict(id=k,src=r['image'],sha=r['sha']))
   refs=[dict(key='layout_'+k,kind='main',label='候选位置图',images=[dict(path=r['image'],tag=k,name='只看位置与距离',role='仅作空间提示。椭圆只代表人的位置，最终画面不出现椭圆。')])]
  items.append(dict(id='oval'+k,chapter=sid,shot='st'+str(i%4+1),t=u,end=(i+1)*step,title=k+'　'+r['label'],image=r['image'],frames=[dict(t=u,image=r['image'])],badge='候选位置图'if refs else '仅审看',note=r['description'],referencePacks=refs))
 card=Z/'grove_16.zip'
 with zipfile.ZipFile(card,'w',zipfile.ZIP_STORED)as folder:
  for r in ix:folder.write(R/r['image'],r['id']+'.png')
  folder.writestr('README.txt','\n'.join(r['id']+'　'+r['label']+'　'+r['description']for r in ix))
 v=sha(U/'index.json')[:12];links=[dict(label='实机 · 扑击与风咒',href='/episode-preview?path='+rel(E/'previews/ep03_grove_playback'))]
 q=dict(kind='storyboard',part='ep03',version=3,lang='zh',title=title,eyebrow='林战重排　/　关键节点图审',tagline='白色椭圆只标人的位置。K01、04、09、11、14 是候选参考，其他图只供审看。按游戏战斗曲翻页，时长待定。',editVersion=v,audio=rel(track),duration=duration,items=items,chapters=chap,cues=[],downloads=[dict(label='下载 16 张无字图',file=card.name)],navigation=links,notes=[dict(title='给模型保留的空间',items=['不传旧片、白模、真人分镜或动作视频。椭圆由真人替代，表情、招式细节、运镜和风效自由发挥。','候选图按段选用，不把整套分镜当作必须逐帧抵达的姿势。K11 和 K12 之间由大妖施放一次风咒。'])])
 wr(Z/'audio_preview.json',q)
 f=A/'_internal/review_navigation.json';n=rd(f);sh=sha(f)
 if not(U/'before_nav.json').exists():wr(U/'before_nav.json',n)
 a=n['scenePreviews']
 if not any(x['path']==rel(Z)for x in a):
  prev=next(x for x in a if x['id']=='s32-s33')
  assert prev['path'].endswith('ep03_grove_strike')
  a.remove(prev);a.insert(next(i for i,x in enumerate(a)if x['id']=='s23-s43')+1,dict(id='s32-s33',title=title,path=rel(Z),audio=True,part='ep03'))
 for r in a+n['sceneCuts']:
  if r['path'].split('/')[-1]in ['ep03_grove_guard','ep03_grove_guard_cut','ep03_grove_screen','ep03_grove_boards','ep03_grove_motion','ep03_grove_run','ep03_grove_shelter','ep03_grove_blocking'] and not r['title'].startswith('旧版'):r['title']='旧版 · '+r['title']
 t=f.with_suffix('.oval.tmp');wr(t,n);assert sha(f)==sh;t.replace(f)
 link='/episode-preview?path='+rel(Z)+'&audio=1&v='+v
 wr(U/'selection.json',dict(stage='picture_review',allow_submission=False,video_refs=[],motion_refs=[],candidates=picks,main=link,game=links[0]['href'],board=sha(Z/'audio_preview.json')))
 print(link)
if __name__=='__main__':
 if 'publish'not in sys.argv:compose()
 if 'grid'not in sys.argv:publish()
