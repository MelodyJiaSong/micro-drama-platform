from common34 import *
from tools.character_sheet import compose
from PIL import Image
role=li.name
homepage='http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake'
def put(a,b):
 if a!=b:promote(a,b)
def prep(times):
 stage=work/'views';stage.mkdir(exist_ok=True)
 for key,sec in zip(['front','side','back'],times):
  f=stage/f'{role}_{key}.png'
  if sec=='photo':put(portrait,f)
  else:ff('-ss',str(sec),'-i',video,'-frames:v','1',f)
 out=compose(stage,role)
 save(work/'angles.json',dict(source=sha(video),seconds=list(times),sheet=out))
 ff('-i',stage/(role+'_views.png'),'-vf','scale=975:-2','-q:v',2,work/'angles.jpg')
def audition_sound():
 f=work/(role+'_ZL10.mp3')
 ff('-i',video,'-map','0:a:0','-vn','-c:a','libmp3lame','-b:a','192k',f)
 return f
