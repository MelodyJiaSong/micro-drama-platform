from scout import *
from direction import G
from concurrent.futures import ThreadPoolExecutor
F=I/'motion';F.mkdir(exist_ok=True);plan={}
for s in range(32,38):
 u=[x for x in O['items']if x['chapter']=='s'+str(s)];l=0
 for j,(h,ids,d) in enumerate(G[s],1):
  seq=u[l:h];a=seq[0]['t'];b=seq[-1]['end']
  plan[f'ep1_s{s}_g{j}']=dict(n=s,sub=j,a=a,b=b,frames=round((b-a)*24),times=[round(z['t']-a,5) for z in seq],shots=[z['shot']for z in seq],story=d)
  l=h
wr(F/'plan.json',plan)
def setcode(key):
 p=F/key;p.mkdir(exist_ok=True)
 ori=(I.parent/'motion_stride/motion.py').read_text('utf8')
 code=ori[:ori.index('# The two camera reels')].replace('end=827','end='+str(plan[key]['frames'])).replace('  neutral(fn,i,shoulder,target,pole)','  fist[i]=neutral(fn,i,shoulder,target,pole)')
 suffix=ori[ori.index('# Generate editable scene'):].replace('[[1,468],[469,827]]','[[1,end]]').replace('Through water','Island').replace('chase.blend','island.blend')
 suffix=suffix[:suffix.index('for f,name in')]+'for f,name in [(1+round(v*24),k) for k,v in zip(rec["shots"],rec["times"])]:\n'+suffix[suffix.index(' scene.timeline_markers.new'):]
 suffix=suffix[:suffix.index("scene['notes']")]+"scene['notes']='EP03 | "+key+" | body and contact points | hand spheres, 24 fps'\n"+suffix[suffix.index('bpy.context.preferences.filepaths.save_version'):]
 code+='\n'+(I/'play3.py').read_text('utf8')+'\n'+suffix
 (p/'anim.py').write_text(code,'utf8')
 gl=(I.parent/'motion_abyss/play.py').read_text('utf8').replace("base/'_internal/runtime'","base.parents[2]/'motion_abyss/_internal/runtime'").replace('smoothstep(18.14,20.44,tm)','0.0').replace('.59*exp(-pow(abs(tm-19.5)*10.5,2.))','0.0').replace('init(1440,810)','init(1280,720)').replace('im=np.mean([render(idx,d) for d in [-1/6,0,1/6]],axis=0,dtype=np.float32).round().astype(np.uint8)','im=render(idx)').replace('-.225*clamp','-.042*clamp')
 (p/'gl.py').write_text(gl.replace("post['tm'].value=t;",''),'utf8')
 return p
def run(key):
 p=setcode(key);j=plan[key];n=j['frames']
 def call(vals):
  subprocess.run(list(map(str,vals)),cwd=p,stdout=log,stderr=subprocess.STDOUT,check=True)
 with (p/'process.log').open('wb')as log:
  call(['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','-b','--factory-startup','-t','4','--python-exit-code','2','-P',p/'anim.py'])
  assert (p/'island.blend').exists()
  print('blend',key,flush=True)
  ts=[round((x+y)*.5,2)for x,y in zip(j['times'],j['times'][1:]+[n/24])]
  call([sys.executable,p/'gl.py','test','test',*ts]);shutil.copy2(p/'test.jpg',I/(key+'.jpg'))
  if 'test' in sys.argv:return
  call([sys.executable,p/'gl.py','frames','0',n])
  call(['ffmpeg','-y','-loglevel','error','-framerate','24','-i','frames/s%04d.jpg','-frames:v',n,'-c:v','libx264','-threads',4,'-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',F/(key+'.mp4')])
  print('render',key,flush=True)
if __name__=='__main__':
 keys=[k for k in plan if not sys.argv[1:] or k[5:7]in sys.argv or k in sys.argv]
 with ThreadPoolExecutor(2)as pool:list(pool.map(run,keys))
