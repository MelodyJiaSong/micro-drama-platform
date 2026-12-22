from scout import *
from direction import G
from concurrent.futures import ThreadPoolExecutor
F=I/'gale4';F.mkdir(exist_ok=True);plan={}
for s,offset,n,times,titles in [(32,0,21,[0,4.5,6.38,8.29,10.1,11.92,13.64,15.68,17.83],'进林听水 落叶逆动 右手握紧 认出伏击 立剑挡扑 退开半步 压低重心 斜劈落地 确认退路'),(33,21,27.5,[0,2.28,3.62,4.82,6.81,8.63,9.55,11.93,13.2,14.25,14.86,16.88,18.23,20.47,23],'妖精堵路 风咒卷来 挡不住 后撤稳住 等藤绷紧 剑脊挡藤 低身让过 换脚抢身 斩断右藤 左藤反扑 再伏身 沿空当跨进 斩落叶冠 看清水面 绕过残藤')]:
 plan[f'ep1_s{s}_g1']=dict(n=s,sub=1,frames=int(24*n),offset=offset,times=times,shots=titles.split())
wr(F/'plan.json',plan)
def setcode(key):
 p=F/key;p.mkdir(exist_ok=True)
 ori=(I.parent/'motion_stride/motion.py').read_text('utf8')
 code=ori[:ori.index('# The two camera reels')].replace('end=827','end='+str(plan[key]['frames'])).replace('  neutral(fn,i,shoulder,target,pole)','  fist[i]=neutral(fn,i,shoulder,target,pole)')
 suffix=ori[ori.index('# Generate editable scene'):].replace('[[1,468],[469,827]]','[[1,end]]').replace('Through water','Island').replace('chase.blend','island.blend')
 suffix=suffix[:suffix.index('for f,name in')]+'for f,name in [(1+round(v*24),k) for k,v in zip(rec["shots"],rec["times"])]:\n'+suffix[suffix.index(' scene.timeline_markers.new'):]
 suffix=suffix[:suffix.index("scene['notes']")]+"scene['notes']='EP03 | "+key+" | body and contact points | hand spheres, 24 fps'\n"+suffix[suffix.index('bpy.context.preferences.filepaths.save_version'):]
 code+='\n'+(I/'wind.py').read_text('utf8')+'\n'+suffix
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
