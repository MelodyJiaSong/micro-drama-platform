from pathlib import Path
import sys,json,os
t=thisdir=Path(__file__).resolve().parent
w=t.parent/'motion_abyss'
os.environ['OPENCV_IO_MAX_IMAGE_PIXELS']='600000000'
(t/'proxy_frames').mkdir(exist_ok=True)
code=(w/'play.py').read_text('utf8')
code=code.replace('base=Path(__file__).resolve().parent','base=w').replace("(base/'frames').mkdir(exist_ok=True)","pass").replace("'frames/s%04d.jpg'%idx","str(thisdir/('proxy_frames/s%04d.jpg'%idx))")
code=code.replace("ctx=gl.create",'''keys=json.loads((w/'keys.json').read_text('utf8'))
removed=[j for j,k in enumerate(keys) if k.split('/')[1].startswith(('skirt','train','mane','ribbon1','ribbon2','branch','mistPine','treeStem','crack','fracture'))]
assert len(keys)==tr.shape[1]
ind=ind[~np.isin(vs[ind,10].astype(int),removed)]
assert len(ind)%3==0
(t/'hidden.json').write_text(json.dumps([keys[j]for j in removed]),'utf8')
ctx=gl.create''')
code=code.replace("float sh=sunlit(n);","float sh=sunlit(n);").replace('vec3 rgb=mix(diffuse,cloud,mist);','''if(cd.x<.47 && d>2.2 && cd.w==0.){
 float back=smoothstep(2.2,6.8,d)*smoothstep(.0,.12,cd.r);
 diffuse=mix(diffuse, vec3(.248,.314,.36)*(.85+.05*up+.043*grain+.085*large), back*.92);
}
vec3 rgb=mix(diffuse,cloud,mist);''')
code=code.replace("cv2.imwrite(name+'.jpg'","cv2.imwrite(str(thisdir/(name+'.jpg'))")
code=code.replace('-.225*clamp','-.029*clamp').replace('init(1440,810)','init(1280,720)')
exec(compile(code,str(w/'play.py'),'exec'))


