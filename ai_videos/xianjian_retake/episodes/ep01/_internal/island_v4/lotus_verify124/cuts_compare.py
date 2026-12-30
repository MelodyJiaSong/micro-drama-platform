from core import *
from PIL import ImageDraw
import cv2
old=read(U.with_name("ep03_lotus_take115")/"preview.json")
new=read(U/'preview.json')
keys={(o['chapter'],o['shot']):o for o in old['items']}
movie=cv2.VideoCapture(old['video']);assert movie.isOpened()
for side,selection in enumerate([[1,2,6,8,9,13,14,17,18,19],[25,26,29,30,36,43,51,56,57,74]]):
 im=Image.new("RGB",(1250,len(selection)*138))
 for i,j in enumerate(selection):
  target=new['items'][j-1];cand=keys[(target['chapter'],target['shot'])]
  for n,p in enumerate([.08,.28,.5,.72,.92]):
   f=round((cand['t']+p*(cand['end']-cand['t']))*movie.get(cv2.CAP_PROP_FPS))
   movie.set(cv2.CAP_PROP_POS_FRAMES,f)
   ok,px=movie.read();assert ok
   im.paste(Image.fromarray(cv2.cvtColor(cv2.resize(px,(244,137),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)),(n*249,i*138))
  ImageDraw.Draw(im).text((5,9+i*138),str(j),fill='white',stroke_width=2,stroke_fill='black')
 im.save(H/f'keep{side}.jpg',quality=91)
movie.release()
