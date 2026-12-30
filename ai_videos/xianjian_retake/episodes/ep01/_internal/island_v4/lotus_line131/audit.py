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
import cv2
from PIL import Image,ImageDraw,ImageFont
G=t['seedance']['groups']
raw=I/'lotus_take115'
def check(g):
 gid=g['id']
 folder=raw/gid
 if not folder.exists():return
 c=read(folder/'manifest.json');o=read(folder/'video.json');r=read(folder/'receipt.json')
 assert sha(folder/'manifest.json')==read(folder/'sent.json')['hash'] and c['inputs']==g['inputs']
 assert all(sha(f['path'])==f['sha256'] for f in c['inputs'])
 assert r['prompt']==(folder/'prompt.txt').read_text('utf8') and r['submit_id']==o['sid'] and o['sha']==sha(folder/'original.mp4')
 return dict(group=gid,files=len(c['inputs']),version='115',views=[f['tag']for f in c['inputs'] if '位置图' in f['role']],hash=sha(folder/'manifest.json'))
records=[check(g) for g in G if g['id']in('S33-G07','S34-G01-1','S34-G01-2','S34-G02-1','S34-G03-1','S34-G03-2')]
write(U/'evidence.json',records)
print([(r['group'],r['files'])for r in records],flush=True)
vid=cv2.VideoCapture(t['video'])
font=lambda s:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',s)
def board(ids,name):
 w,h=416,234;pad=15;top=65;line=h+53
 sheet=Image.new('RGB',(w*3+4*pad,top+len(ids)*line+10),(18,24,31))
 ctx=ImageDraw.Draw(sheet)
 for c,k in enumerate(['上传的外观参考','同组上传的位置图','上一版实际成片']):
  ctx.text((pad+c*(w+pad),15),k,font=font(25),fill='#edebdb')
 for j,k in enumerate(ids):
  item=t['items'][k-1]
  g=next(g for g in G if k in [x['item'] for x in g['shots']]);s=next(x for x in g['shots']if x['item']==k)
  env=next((r for r in g['inputs']if r['name']in ('堤头浮叶','八角台 · 未启动') or '场景外观' in r['role']),None)
  pose=next(x for x in g['inputs'] if x['tag']==s['staging']['view'])
  a=int((item['t']*.46+item['end']*.54)*24)
  vid.set(1,a); f=vid.read()[1]
  for c,r in enumerate([env,pose,None]):
   x=pad+c*(w+pad);y=top+j*line
   if c==2:
    img=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));label=f"{a/24:05.2f} 秒  ·  "+item['chapter'].upper()+' '+item['shot'].upper()
   elif r:
    img=Image.open(r['path']).convert('RGB');label=r['tag']+'  '+r['name']
   else:
    img=Image.new('RGB',(w,h),'#29333b');label='这组没有单独的场景外观图'
   img.thumbnail((w,h));sheet.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2))
   ctx.text((x,y+h+6),label,font=font(19),fill='#bddadb')
 sheet.save(U/name,quality=94)
board([2,3,4,5,6],'opening.jpg')
board([7,8,9,10,11,12,13],'walk.jpg')
board([16,17,18,19,20,21],'glide.jpg')