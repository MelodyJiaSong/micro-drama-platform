from tideblocks import *
import re
BB=I/'broad'
def sub(src,start,stop,repl=''):
 j=src.index(start);return src[:j]+repl+src[src.index(stop,j):]
def prepare(n):
 d=BB/('tide'+str(n));d.mkdir(exist_ok=True)
 old=O/d.name
 src=(old/'anim.py').read_text('utf8')
 src=sub(src,' if first:\n  if ff<64:',' return p,cam,focus,lens',(BB/'widecam.txt').read_text('utf8'))
 # No wind geometry, particles or trajectory. Only the bodies convey the throw.
 src=sub(src,'  cycle=(FRAME-108)','  hop=sin(')
 src=sub(src,'def debris(','def actor(')
 src='\n'.join(line for line in src.split('\n')if 'debris('not in line)
 src=src.replace('xyz(20.75,0,-.081)','xyz(26.81,0,-.081)').replace('12.56+j//5*2.21','18.62+j//5*2.21')
 src=src.replace('6.24*(1.-smooth(290,325,ff))','7.65*(1.-smooth(290,325,ff))')
 src=src.replace('xyz(3.86+shifted','xyz(7.10+shifted').replace('xyz(3.34+shifted','xyz(6.54+shifted')
 src=src.replace('1.81+.34*sin(j)','4.53+.34*sin(j)').replace('1.82+rr*cos(theta)','4.54+rr*cos(theta)')
 src=src.replace('1.24*w-2.35','1.60*w-1.22')
 src=src.replace('2.40+.26*sin(j)','4.35+.26*sin(j)')
 src=sub(src,'   base=vecs([','   base.z+=arc',"""   base=vecs([(0,(4.54,.10,-.21)),(305,(4.54,.10,0)),(358,(4.47,.06,0)),(381,(4.72,.03,-.052)),(401,(.61,-.287,1.11)),(423,(4.45,.10,0)),(511,(4.32,-.46,0)),(529,(4.6,-.62,-.06)),(558,(-1.62,-.83,0)),(568,(-.23,-.84,.04)),(585,(3.55,-.22,0)),(592,(3.64,-.23,.015)),(607,(1.62,-.13,.48)),(629,(4.35,.52,0)),(652,(4.39,.55,.02))],ff)
""")
 src=src.replace('arc(383,400,ff,.81)+arc(402,419,ff,.42)+arc(530,558,ff,1.62)+arc(558,586,ff,.55)+arc(596,606,ff,.29)+arc(606,626,ff,.55)','arc(381,400,ff,.79)+arc(402,423,ff,.59)+arc(529,558,ff,1.57)+arc(558,585,ff,.75)+arc(592,606,ff,.35)+arc(606,629,ff,.67)')
 src=src.replace('scan-.09*dodge','scan-.09*dodge-(.54*pulse(ff,545,557,563,575)if first else 0.)')
 src=src.replace('1.65*hop-.30*(1-emerge)','1.92*hop-.30*(1-emerge)+.27*pulse(ff,79,127,153,180)-.15*pulse(ff,157,180,188,212)')
 src=src.replace('-.4*flinch+.03+.06*sin(3*t)+1.22*collapse','-.25*pulse(ff,84,125,153,175)+.52*pulse(ff,159,183,189,217)+.03+.06*sin(3*t)+1.22*collapse')
 src=sub(src,'   targets=[(19,tip)','   last=origin',"""   # The root stays at the big creature. Vines reach across the clearing instead of bringing bodies together.
   if ff<325:
    v=tip+xyz(.19,.16*i,1.89)*pulse(ff,74,135,152,194)+xyz(-1.79,.15*i,.91)*pulse(ff,158,180,188,228)+xyz(.61,.03*i,.38)*pulse(ff,288,298,311,325)
   elif i<0:
    v=vecs([(325,tip),(333,(6.02,-.57,1.38)),(340,(5.73,-.51,2.14)),(345,(4.81,-.5,2.13)),(354,(2.23,-.32,1.86)),(363,(4.50,-.73,1.58)),(382,(6.43,-.81,.83)),(399,(6.03,-.95,.43)),(420,(5.01,-.67,1.42)),(441,(4.26,-.74,1.69)),(465,(2.93,-.76,.74)),(480,(2.76,-.29,.72)),(487,(2.83,-.23,.59)),(515,tip)],ff)
    v=lerp(v,point,pulse(ff,346,351,355,360))
    v=lerp(v,point,pulse(ff,481,484,486,488))
   else:
    v=vecs([(325,tip),(357,tip),(369,(5.44,.63,1.71)),(378,(2.67,.19,1.85)),(385,(1.07,-.51,1.87)),(394,(3.36,-.44,1.47)),(413,tip),(503,tip),(516,(5.46,.71,1.86)),(526,(2.1,.28,1.78)),(530,(1.34,-.51,1.73)),(544,(5.12,-.20,1.41)),(561,(5.44,.31,.83)),(570,(4.08,.18,.54)),(578,(3.94,.21,.44)),(591,tip)],ff)
    v=lerp(v,point,pulse(ff,574,577,579,584))
   dead=smooth(486,504,ff) if i<0 else smooth(579,604,ff)
   origin=center+xyz(-.12+.47*collapse,.39*i,.64-.43*collapse)
   v=lerp(v,origin+xyz(-.22,.3*i,-.19),dead)
""")
 src=src.replace('-.2,i*.22,.34+.16*sin(6*t)','-.21,i*.258,.16+.114*sin(6*t)')
 src=src.replace('q=0','q=0')
 # A few real leaves are retained for the editorial cut only. The second pass hides them for the motion plate.
 src=src.replace("ell(fx,'leaf'+str(j)","ell(geom('LeafCue'),'leaf'+str(j)")
 src=src.replace("scene['notes']='EP03 |","scene['notes']='EP03 wide / action only |")
 (d/'anim.py').write_text(src,'utf8')
 gl=(old/'gl.py').read_text('utf8')
 if ' if(cycle>0.'in gl:
  gl=sub(gl,' if(cycle>0.',' float a=length(uv*2.-1.);')
 gl=gl.replace('uniform vec3 rightv,upv,fw,camera;uniform float cycle;','uniform vec3 rightv,upv,fw;')
 gl=re.sub(r"post\['camera'\].*?;post\['cycle'\].*?;","",gl)
 gl=gl.replace('poses=tr[idx]',"""poses=tr[idx]
 if 'clean' in sys.argv:
  poses=poses.copy();poses[cue]=0""")
 gl=gl.replace('ctx=gl.create_standalone_context',"""import json
cue=[i for i,k in enumerate(json.loads((base/'keys.json').read_text()))if k.startswith('LeafCue/')]
ctx=gl.create_standalone_context""")
 gl=gl.replace("cv2.imwrite('frames/s%04d.jpg'%idx","cv2.imwrite(('clean/'if 'clean'in sys.argv else 'frames/')+'s%04d.jpg'%idx")
 assert 'cycle' not in gl and 'whorl'not in src and 'vortex' not in src
 (d/'gl.py').write_text(gl,'utf8')
 return d
def shoot(n):
 d=prepare(n);marks=[a for a,b in parts[n]]
 def call(cmd):subprocess.run([str(x)for x in cmd],cwd=d,stdout=log,stderr=subprocess.STDOUT,check=True)
 def video(sub,path):
  call(['ffmpeg','-nostdin','-v','error','-y','-framerate',24,'-i',sub+'/s%04d.jpg','-frames:v',720,'-c:v','libx264','-threads','4','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',path])
 with (d/'run.log').open('wb')as log:
  call(['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','-b','--factory-startup','-t','4','--python-exit-code','2','-P',d/'anim.py'])
  print('blend',n,flush=True)
  call([sys.executable,d/'gl.py','test','proof',*[(a+b)/48 for a,b in zip(marks,marks[1:]+[720])]])
  print('proof',n,flush=True)
  if 'test'in sys.argv:return
  call([sys.executable,d/'gl.py','frames',0,720])
  video('frames',BB/f'motion{n}.mp4')
  print('main',n,flush=True)
  if n==32:
   (d/'clean').mkdir(exist_ok=True)
   call([sys.executable,d/'gl.py','frames',0,313,'clean'])
   for j in range(313,720):shutil.copy2(d/'frames'/('s%04d.jpg'%j),d/'clean'/('s%04d.jpg'%j))
   video('clean',BB/'ref32.mp4')
  else:shutil.copy2(BB/f'motion{n}.mp4',BB/f'ref{n}.mp4')
  print('clean',n,flush=True)
if __name__=='__main__':
 plan=rd(O/'plan.json')
 wr(BB/'plan.json',plan)
 with ThreadPoolExecutor(2)as ex:list(ex.map(shoot,[n for n in (32,33) if len(sys.argv)==1 or 'test'in sys.argv or str(n)in sys.argv]))

