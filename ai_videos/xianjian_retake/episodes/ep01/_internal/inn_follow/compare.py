from pathlib import Path
from playwright.sync_api import sync_playwright
import json,subprocess,hashlib
q=Path(__file__).resolve().parent;ep=q.parents[1];drama=ep.parents[1];root=drama.parents[1]
cc=drama/'2_世界观人设/_internal/continuity.json'
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def rel(f):return f.relative_to(root).as_posix()
out=drama/'2_世界观人设/_internal/客栈三客对照';out.mkdir(exist_ok=True)
world=read(cc);cards={c['id']:c for g in world['groups']for c in g['cards']if 'id'in c}
g2=drama/'0_research/game_capture/_internal/G002/r01';g4=drama/'0_research/game_capture/_internal/G004/r01'
style="""<!doctype html><meta charset=utf-8><style>
*{margin:0;box-sizing:border-box}body{background:#f5f1e8;color:#262f2a;font-family:"Microsoft YaHei",sans-serif;padding:23px 29px;width:1250px}header{display:flex;align-items:baseline;gap:22px;margin-bottom:17px}header b{font-size:29px;letter-spacing:2px}header span{font-size:16px;color:#626a63}header strong{margin-left:auto;color:#864b26;letter-spacing:2px;font-size:15px}
.head,.row{display:grid;grid-template-columns:322px 179px 408px 241px;gap:14px}.head{font-size:17px;line-height:35px;font-weight:bold;background:#263e3a;color:#fff4db}.head div{padding-left:12px}
.row{border-bottom:1px solid #bfc6bb;padding:15px 0;align-items:stretch}section{display:flex;gap:4px;align-items:center;position:relative;justify-content:center;height:276px;overflow:hidden;background:#1a201c}section img{width:100%;height:100%;object-fit:contain}.closer{flex-direction:column;align-items:stretch}.closer b{background:#171c18e3;color:white;padding:3px 10px;position:absolute;bottom:0;right:0;font-size:13px;font-weight:400}.front{background:#e4dbcc}.crop{position:relative;overflow:hidden;flex:none}.crop img{position:absolute;display:block;width:auto;height:auto;max-width:none}.px img{image-rendering:pixelated}aside{padding:9px 6px 0 5px}aside h2{font-size:24px;letter-spacing:2px;margin-bottom:13px}aside p{font-size:17px;line-height:1.64;margin-bottom:9px;text-align:justify}aside i{font-style:normal;color:#99512e;font-weight:600}footer{padding-top:14px;font-size:15px;color:#575e59}
</style>"""
def region(p,x,y,w,h,tw,th,px=0):
 scale=min(tw/w,th/h)
 return f'<div class="crop {"px" if px else ""}" style="width:{tw}px;height:{th}px"><img src="{p.as_uri()}" style="transform-origin:0 0;transform:scale({scale});left:{(tw-w*scale)/2-x*scale}px;top:{(th-h*scale)/2-y*scale}px"></div>'
def orig(p):return f'<img src="{p.as_uri()}">'
def pix(dir,file,c,w):return region(dir/(file+'.png'),*c,w,276,1)
hero=pix(g2,'lface',(9,13,72,95),190)+pix(g2,'leader',(82,31,27,58),128)
blue=pix(g2,'leader',(50,4,26,53),150)+pix(g4,'line02',(168,60,28,54),157)
gray=pix(g4,'guests',(162,29,29,53),154)+pix(g2,'leader',(19,34,26,56),157)
info=[
('c3',hero,'pic2_11',419,0,835,682,'S2 · 00:27','黑头巾、浓眉、八字胡和白领都在。','游戏里的脸更宽，腮边胡须更厚。剧照把胡梢拉得很长，下巴也更尖。'),
('c4',blue,'pic4_15',658,0,622,419,'S4 · 00:43','蓝头巾、黄斜襟和腰带能对上。','实机的蓝色亮得多，衣襟黄线很醒目。剧照压成了藏青，黑背心也占了更多面积。'),
('c5',gray,'pic4_15',0,0,604,408,'S4 · 00:43','浅褐帽、斜背带和短须还认得出。','实机衣服偏青蓝，剧照接近炭灰。背带更窄，原图腰侧那根长物件也看不清了。')]
rows=[]
for id0,game,pic,x,y,w,h,tm,ok,diff in info:
 c=cards[id0];f=root/c['images'][1]['path']
 row=f"""<article class=row><section>{game}</section><section class=front>{orig(f)}</section><section class=closer>{region(q/(pic+'.png'),x,y,w,h,408,276)}<b>{tm}</b></section><aside><h2>{c['name']}</h2><p>{ok}</p><p><i>偏差　</i>{diff}</p></aside></article>"""
 rows.append(row)
head=style+'<header><b>客栈里的三位客人</b><span>角色造型对照　／　第一集</span><strong>余杭客栈　·　内部审看</strong></header><div class=head><div>游戏实机 · 放大</div><div>定妆正面</div><div>剪辑版剧照 · 局部</div><div>对照笔记</div></div>'
end='<footer>只有头领有独立对话头像。两位随从依据实机行走图比较，不能据此确定年龄和五官。剧照时间从各场开头算起。</footer>'
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');pg=b.new_page(viewport={'width':1250,'height':400})
 def snap(n,body):
  f=q/(n+'.html');f.write_text(body,'utf8');pg.goto(f.as_uri());pg.evaluate("async()=>Promise.all([...document.images].map(x=>x.decode()))");pg.screenshot(path=str(out/(n+'.png')),full_page=True);print(n)
 
 for j,r in enumerate(rows):
  s='c'+str(j+3)
  rest='<div style="display:grid;grid-template-columns:1fr 1fr;gap:15px;color:#535b54;font-size:16px;padding-top:15px">'
  for path,cap in [(g2/'leader.png','游戏实机 · 二楼走廊'),(q/'pic2_5.png','第二场 · 00:12　迎客　／　从左到右是头领、蓝巾、青衣')]:
   rest+='<div>'+cap+'<section style="background:#282522;height:358px;margin-top:8px;'+('image-rendering:pixelated'if path.suffix=='.png' and path.parent==g2 else '')+'">'+orig(path)+'</section></div>'
  snap(s,head+r+rest+'</div>'+end)
 snap('trio',head+''.join(rows)+rest+'</div>'+end)
 b.close()
(out/'sources.json').write_text(json.dumps(dict(game=[rel(g2/(n+'.png'))for n in ['leader','lface']]+[rel(g4/(n+'.png'))for n in ['line02','guests']],film=[[rel(q/f'edit{i}/picture.mp4'),k,read(q/f'edit{i}/edl.json')['marks'][k-1]['photoAt']]for i,k in [(2,5),(2,11),(4,15)]],casting=[cards[k]['images'][1]['path']for k in ['c3','c4','c5']],purpose='仅供审看，无生成授权。'),ensure_ascii=False,indent=2),'utf8')
