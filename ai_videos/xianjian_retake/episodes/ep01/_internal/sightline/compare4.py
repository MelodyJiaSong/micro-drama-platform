from sides4 import *
from concurrent.futures import ThreadPoolExecutor
def sidebyside(a,b):
 prev=oldq/'edit2/s2_welcome_cut.mp4'
 ts= [13.65,13.97,14.43,15.18,36.08,36.35,37.21,37.72]
 assert len(a)==len(b)==4
 tasks=[(f,s)for f,ti in [(prev,ts[:4]),(movie(2),a),(prev,ts[4:]),(movie(2),b)]for s in ti]
 with ThreadPoolExecutor(4)as pool:images=list(pool.map(lambda job:photo(job[0],job[1],432),tasks))
 w,h=images[0].size
 from PIL import ImageFont
 ft=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
 pic=Image.new('RGB',(w*4,(h+50)*4),(21,23,29));dw=ImageDraw.Draw(pic)
 for st,(i,u)in enumerate(zip(images,tasks)):
  ix=st//4;x=(st%4)*w;y=ix*(h+50)
  label=['上一版　招呼伙计','本版　招呼伙计','上一版　递赏钱','本版　递赏钱'][ix]
  pic.paste(i,(x,y+44));dw.text((x+8,y+8),label+'     %.2f 秒'%u[1],font=ft,fill='#b5eee0'if ix%2 else'#e5d6c4')
 out=ep/'previews'/inn/'_internal/eyelines.jpg';out.parent.mkdir(parents=True,exist_ok=True)
 pic.save(out,quality=94)
 shutil.copy2(out,l/'matched.jpg')
 save(l/'matched.json',dict(before=sha(prev),now=sha(movie(2)),moments=[ts[:4],a,ts[4:],b],picture=sha(out)))
if __name__=='__main__':
 values=list(map(float,sys.argv[1:]));sidebyside(values[:4],values[4:])
