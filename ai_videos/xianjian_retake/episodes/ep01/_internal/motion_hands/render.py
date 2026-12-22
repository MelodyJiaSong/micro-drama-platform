from pathlib import Path
import sys,json,os
t=thisdir=Path(__file__).resolve().parent
w=t
os.environ['OPENCV_IO_MAX_IMAGE_PIXELS']='600000000'
(t/'proxy_frames').mkdir(exist_ok=True)
code=(w.parent/'motion_abyss/play.py').read_text('utf8').replace("base/'_internal/runtime'","base.parent/'motion_abyss/_internal/runtime'")
code=code.replace('base=Path(__file__).resolve().parent','base=w').replace("(base/'frames').mkdir(exist_ok=True)","pass").replace("'frames/s%04d.jpg'%idx","str(thisdir/('proxy_frames/s%04d.jpg'%idx))")
code=code.replace("float sh=sunlit(n);","float sh=sunlit(n);").replace('vec3 rgb=mix(diffuse,cloud,mist);','''if(cd.x<.47 && d>2.2 && cd.w==0.){
 float back=smoothstep(2.2,6.8,d)*smoothstep(.0,.12,cd.r);
 diffuse=mix(diffuse, vec3(.248,.314,.36)*(.85+.05*up+.043*grain+.085*large), back*.92);
}
vec3 rgb=mix(diffuse,cloud,mist);''')
code=code.replace("cv2.imwrite(name+'.jpg'","cv2.imwrite(str(thisdir/(name+'.jpg'))")
code=code.replace('-.225*clamp','-.029*clamp').replace('init(1440,810)','init(1280,720)')
exec(compile(code,str(w/'play.py'),'exec'))


