from plan import *
from PIL import Image
def ff(*args):subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
def views(i):
 c=actor(i);return c/'views'/(c.name+'_views.png')
def raw(i):
 return actor(i)/'_internal/casting/angles.png' if i>40 else views(i)
def show(ids,name):
 dest=w/'qc'/name;dest.mkdir(exist_ok=True,parents=True)
 def each(args):
  j,i=args;f=raw(i)
  if f.exists():ff('-i',f,'-vf','scale=480:260:force_original_aspect_ratio=decrease,pad=480:260:(ow-iw)/2:(oh-ih)/2','-q:v',2,dest/f'{j:02}.jpg')
 with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(each,enumerate(ids)))
 ff('-start_number',0,'-i',dest/'%02d.jpg','-vf',f'tile=2x{(len(ids)+1)//2}:padding=2:margin=2','-frames:v',1,'-q:v',2,w/(name+'.jpg'))
def vid(i):
 c=actor(i);base=c/(c.name+'_turntable.mp4')
 if base.exists():return base
 if i in (4,5,6):return None
 if i==35:return next(c.rglob('L57_costume.mp4'))
 if i==37:return next(c.rglob('YR17_wuxia.mp4'))
 return next(c.rglob(c.name+'_turntable.mp4'),None)
if __name__=='__main__':show(list(map(int,sys.argv[2:])),sys.argv[1])
