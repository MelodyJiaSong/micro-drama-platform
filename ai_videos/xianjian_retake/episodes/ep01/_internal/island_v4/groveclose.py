from groveguide import *
sys.path.insert(0,str(R))
from tools.production_checklist import ProductionChecklist
d=rd(U/'selection.json');old=rd(F/'before_selection.json');q=rd(Z/'audio_preview.json')
assert d['board']==sha(Z/'audio_preview.json')==rd(U/'viewcheck.json')['board']==rd(U/'tested.json')['board']
assert set(k for k,v in q.items()if v!=rd(F/'before_board.json').get(k))=={'editVersion','motionStudy','downloads'}
ck=D/'production_checklist.json';stamp=sha(ck);s=rd(ck)
m=E/'EP03-review.md';orig=sha(m);md=m.read_text('utf8')
for k in ['motion','refs','main']:
 assert old[k]in md;md=md.replace(old[k],d[k])
md=md.replace('blender_glade_42s_r2.zip',q['downloads'][1]['file']).replace('两段均为 42 秒，可切换林间全景和单人侧拍。','三版均为 42 秒，可切换林战分镜、单人侧拍和两版对比。13 个镜头均有独立 Blender 工程，按每秒 48 帧制作。')
marker='## 林战重排 · 本轮审看'
md=md.replace(marker,marker+'\n\n[林战白模 · 13 镜连看](http://127.0.0.1:8766'+d['motion']+')　·　[拆镜工程、分段视频与参考笔记](previews/ep03_grove_oval/'+q['downloads'][1]['file']+')\n\n先选「两版对比」，左边是上版，右边是新版。SH04 看挡开之后如何接劈，SH12 看后脚抬跟、抢进和转腰。最后几步仍有些硬，先看动作再定参考。')
shutil.copyfile(m,F/'before_review.md')
tmp=F/'review.stage';tmp.write_text(md,'utf8');assert sha(m)==orig;tmp.replace(m)
entries=s['inputs']
status='unrelated binding preserved'
if entries.get(rel(m))==orig and entries.get(rel(Z/'audio_preview.json'))==old['board']and entries.get(rel(U/'selection.json'))==sha(F/'before_selection.json')and all(x['status']=='pending'for x in s['items'].values())and sha(ck)==stamp:
 shutil.copyfile(ck,F/'before_pending.json')
 c=ProductionChecklist();c.bind(D,list(entries));c.current(D,c.load(D));assert all(x['status']=='pending'for x in c.load(D)['items'].values());status='still pending'
wr(F/'checked.json',dict(hash=d['board'],web=rd(U/'viewcheck.json'),reopen=rd(F/'reopen.json'),motionControls=rd(F/'movement.json'),notes=sha(m),paidActions=0,release=status,vision='作为林间救急的动作试演，让人看清他是冒险赶路的生手，先躲、后挡，最后才敢冲上去。抽查第 36 秒的抢步仍较硬，保留对比供审看。'))
print(status,d['motion'],d['game'])
