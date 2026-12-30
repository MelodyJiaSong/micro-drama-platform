from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_line131'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take130'
B=E/'previews/ep03_lotus_lab130'
C=E/'previews/ep03_lotus_take131'; J=E/'previews/ep03_lotus_lab131'; t=read(T/'preview.json');b=read(B/'preview.json')
import numpy as np
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
from PIL import Image, ImageDraw, ImageFont,ImageOps
from concurrent.futures import ThreadPoolExecutor
import requests
z=U/'assess';rows131=read(z/'report.json')
sets=[
('A1','简模痕迹  ·  荷叶与第一尊','当时上传的简化空景','成片画面',[
(14,0,'石台边缘和水面发亮，像贴图。','让四块砖和石台边缘接上前镜。'),
(15,0,'褐叶边缘厚硬，接近圆盘。','脚尖压下叶缘，水沿着受力处漫上来。'),
(19,0,'石柱的斜纹和远处叶片几乎照搬。','保留惊喜反应，改用湿石柱和自然倒影。'),
(22,0,'第一尊背后是成排的厚绿圆片。','保留石像高出人的比例，接上靠岸位置。'),
(23,0,'水面像一层斜纹，柱影边界生硬。','保持从右胯取锤的方向，拍清取锤动作。'),
(24,0,'石像两侧露出重复的绿圆盘。','沿用上一镜水面，把锤头贴到同一处膝甲。'),
(25,0,'挥锤时简模柱阵仍然占据后景。','人物不换边，接准试锤时选的落点。'),
(30,0,'斜纹粗柱又出现，和取莲子时的柱子不同。','对齐前镜柱缝和水色，保留收好莲子的动作。')]),
('A2','简模痕迹  ·  换叶到最后一尊','当时上传的简化空景','成片画面',[
(31,0,'叶片厚度接近，水纹重复。','交代两片青叶接到另一片褐叶的路线。'),
(32,0,'踩上青叶，侧面像硬底踏板。','落脚处下沉、离脚回弹，叶厚足以承人。'),
(40,0,'白玉台外的岛边生硬，水面显得平。','按认出观音那一镜的山雾和水色重建。'),
(41,0,'举锤时，背后的方柱齐整得像灰块。','锤停在白衣前，保持与台座的距离。'),
(43,0,'反打又切回平水和斜纹柱，与正打不一致。','保留认错后的神情，沿用正打的山水。'),
(52,0,'前镜的薄青叶跳成一排厚绿垫。','延续前镜叶缘和落脚方向，交代锤在何处。'),
(53,0,'后景出现一长排形状相同的褐叶。','承接上一镜两青一褐的路径，落到第五台。'),
(62,0,'借用了第一尊的旧素材，背景又冒出绿圆片。','从第六尊受击处接拍，保留锤已碎的状态。')]),
('B','跨镜连续性','对照镜头','建议重拍的镜头',[
(16,15,'试叶时脚在石台，切过来身后变成青叶路。','完整交代后脚离台和褐叶第一次滑走。'),
(26,46,'第一尊与第四尊的阳光、荷花和石台几乎重叠。','把第一尊接回折堤，第四尊保留现有画面。'),
(34,2,'第二尊背后复现了入口的台阶和林岸。','改用第二尊的远岸，拍清楚他已到对岸。'),
(48,46,'第四尊的乱石切近后变成几个黑方块。','沿用刚才碎石的形状和落点，人物转看水面。'),
(55,54,'第五尊碎后，石台骤缩，人物像巨人。','锁定石台直径，保留人物和碎块的真实比例。')]),
('C','入口观感  ·  建议一起改善','当时上传的位置图','成片画面',[
(2,0,'俯拍的前景虚化和整齐堤岸有沙盘感。','让观众看见真实岸线、池深和远山。'),
(3,0,'石堤太规整，雾挡住石墙与水面的交界。','保持空手跑到堤头，明确石堤离水多高。'),
(4,0,'叶路等距直通对岸，迷宫显得太小。','让近叶遮住部分水路，远端藏进雾里。'),
(6,0,'与前面远景同一排布，荷叶像固定踏步。','沿用新远景，让后脚离岸时叶片受力。'),
(10,0,'回望入口时，石柱排列像复制出来的。','反打承接新堤头，石柱高低和苔线有变化。')])]
def label(r):return r['key'].replace('_','  ').upper()
def tm(t):return f"{int(t//60):02}:{t%60:04.1f}"
def build(spec):
 code,title,col1,col2,entries=spec
 def font(n,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd' if bold else 'msyh')+'.ttc',n)
 pace=243; y0=161
 img=Image.new('RGB',(1424,y0+len(entries)*pace+28),'#111a20');dr=ImageDraw.Draw(img)
 cream='#f6f4e8';mint='#94dece';muted='#b3c6d0'
 def txt(x,y,v,n=22,color=cream,bold=False):dr.text((x,y),v,font=font(n,bold),fill=color)
 txt(34,19,'荷叶水阵    /    131 版    /    审看建议    '+code,19,mint)
 txt(34,55,title,33,cream,True)
 for x,w in zip((34,454,878),(col1,col2,'画面问题与补拍建议')):txt(x,116,w,21,muted)
 result=[]
 for j,(k,comp,reason,aim)in enumerate(entries):
  y=y0+pace*j;r=rows131[k-1]
  a=z/f'{k:02}_1.jpg'
  src=z/f'{comp:02}_1.jpg' if comp else Path(r['ref' if code=='C' else 'layout'])
  for x,p in [(34,src),(454,a)]:
   im=Image.open(p).convert('RGB');im.thumbnail((403,227),Image.Resampling.LANCZOS)
   img.paste(im,(x+(403-im.width)//2,y+(227-im.height)//2))
  txt(878,y+11,label(r),26,mint,True);txt(1170,y+16,tm(r['at'])+' – '+tm(r['end']),18,muted)
  txt(878,y+66,reason,20);txt(878,y+111,aim,20)
  txt(878,y+185,('对照  '+label(rows131[comp-1])) if comp else '原拍组  '+r['group'],18,muted)
  dr.line((878,y+224,1387,y+224),fill='#32464e')
  result.append(dict(**r,issue=reason,aim=aim,context=[rows131[q]['key']for q in (k-2,k)if q in range(len(rows131))],compared=src.as_posix(),category=code))
 p=z/(code+'.jpg');img.save(p,quality=93);img.thumbnail((760,1100));img.save(z/(code+'-qc.jpg'),quality=90)
 res=requests.get('http://127.0.0.1:8766/api/media',params={'path':p.as_posix()},timeout=20)
 assert res.ok and hashlib.sha256(res.content).hexdigest()==sha(p)
 return result
with ThreadPoolExecutor(max_workers=3)as ex: rv=sum(list(ex.map(build,sets)),[])
assert len(rv)==len(set(r['key']for r in rv))==26
rec=dict(take=read(C/'preview.json')['sha256'],sampling=[.12,.52,.88],status='建议，未提交',proposed=rv,keep=[x['key']for x in rows131 if x['index'] not in {r['index'] for r in rv}])
write(z/'recommendations.json',rec)
print(len(rv),len(rec['keep']),round(sum(x['end']-x['at'] for x in rv),2))