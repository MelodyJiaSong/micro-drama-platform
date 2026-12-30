from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核表面.py').read_text('utf8').split('def ext_measure(')[0])
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15);bold=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',17)
cam={q['camera'].split(' ')[1]:q for q in table('cameras.tsv')}
def proj(name,r):
 c=cam[name]
 f=540/math.tan(math.radians(float(c['vfov'])/2))
 xyz0=np.array([float(c[k]) for k in 'xyz'])
 m=rot(*[float(c[k]) for k in ('rx','ry','rz')])
 x,y,z=m.T@(r-xyz0)
 return np.array([960+f*x/z,540-f*y/z])
view=local.parents[1]/'wrist/k2006'
wrists=list(csv.DictReader((u/'右腕轨迹.tsv').read_text('utf8').splitlines(),delimiter='\t'))
for n,frames in enumerate([range(27,32),range(32,37),range(37,42),range(42,46),range(51,55),range(55,59),range(62,66),range(66,70)],1):
 board=Image.new('RGB',(4*358,len(frames)*292),'#101c26');d=ImageDraw.Draw(board)
 for z,i in enumerate(frames):
  l=limbs[i];m=motion[i]
  for k,c in enumerate(['Back','FieldBack','High','Wide']):
   path=view/(c+'_'+str(i)+'.png')
   if c=='Wide':
    import subprocess
    bb=subprocess.check_output(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-threads','1','-i',str(pub/'k2006_Wide_Composite.mp4'),'-filter_threads','1','-vf',f'trim=start_frame={i}:end_frame={i+1},format=rgb24','-threads','1','-f','rawvideo','-'],creationflags=subprocess.CREATE_NO_WINDOW)
    image=Image.frombytes('RGB',(1920,1080),bb)
   else:image=Image.open(path).convert('RGB')
   wr=xyz('RW');el=xyz('RE');tip=vec(m,'fingertip');ax=wr+.17*(el-wr)
   x,y=map(round,proj(c,ax))
   patch=image.crop((x-178,y-128,x+178,y+128))
   col=k*358;row=z*292;board.paste(patch,(col,row))
   note={"Back":"右掌转角 %.2f°"%float(wrists[i]['palm_step_deg']),"FieldBack":"右腕移动 %.2f mm"%float(wrists[i]['wrist_step_mm']),"High":"右肘移动 %.2f mm"%float(wrists[i]['elbow_step_mm']),"Wide":"食指尖移动 %.2f mm"%float(wrists[i]['tip_step_mm'])}[c]
   d.text((col+6,row+262),f'U{i}   {c}   '+note,font=font,fill='white')
 board.save(u/f'右手复验{n}.png')
