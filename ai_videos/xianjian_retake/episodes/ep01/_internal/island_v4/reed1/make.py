from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,subprocess,json,shutil
W=Path(__file__).resolve().parent;I=W.parent
ref=I/'spar5/ep1_s33_g1'
a=ref.joinpath('anim.py').read_text('utf8')
base=(a[:a.index('def sword(')]+a[a.index("revolve('ball'"):a.index('def hero(')]).replace('  if str(n).startswith','  if str(n).startswith')
tail=a[a.index('# Generate editable scene'):].replace('ep1_s33_g1','Stunt rehearsal')
notes={
'a':(13.5,'扑击与格挡',[0,1.425,2.67,3.23,3.875,4.58,6.42,7.34,8.31,9.21,10.34,12.23],'发现异动 露出眼睛 压低蓄力 第一扑 架刀后退 看一眼刀 定住重心 让开第二扑 侧后方回身 趁落地斜劈 确认威胁解除 听见更深处的动静'),
'b':(14.5,'藤袭与脱身',[0,1.81,2.37,3.42,4.24,5.42,6.23,7.13,7.94,9.351,10.27,10.85,11.54,13.2],'看清对手的位置 高藤先到 压身让过 低藤绕脚 失衡着地 撑起上身 劈断绷紧的藤 收脚起身 冲入空地 叶甲挡刀 反扑逼近 挡住重击 退到树前 重新站稳'),
'c':(16,'风咒与破甲',[0,1.2,3.122,3.678,4.41,5.98,6.766,7.374,8.7,9.446,10.422,12.279,12.58,13.464,14.74],'隔空对峙 叶甲张开 第一道风 绕到树根后 贴树避开第二阵风 树梢受力 断枝回落 卡开叶甲 看见露出的根 从树后起身 穿过空地 扬刀 斩根 叶甲倒下 收刀缓气'),
'd':(12,'荷池迷宫',[0,2.39,4.53,6.8,9.64],'走到堤边 驻足看水 目光落在荷叶上 越肩抬高 望向迷宫深处')}
plans={k:dict(frames=round(t*24),title=n,times=tm,shots=names.split())for k,(t,n,tm,names)in notes.items()}
(W/'plan.json').write_text(json.dumps(plans,ensure_ascii=False,indent=2),'utf8')
def run(k):
 p=W/k;p.mkdir(exist_ok=True);n=plans[k]['frames']
 code=base.replace('end=276','end='+str(n)).replace("fps=24; end=827","fps=24; end="+str(n))
 code+='\nend='+str(n)+'\n'+'\n'.join((W/(s+'.py')).read_text('utf8') for s in ['forms','action','garden','direct'])+'\n'+tail
 (p/'play.py').write_text(code,'utf8')
 gl=(ref/'gl.py').read_text('utf8').replace("scale=16 if 3.<t<29.64 else 6.3","scale="+('17.' if k=='d'else '10.1')).replace("center=row[8:11]if not 8.16<t<10.57 else a","center=np.array([6.,0.,.5])"if k=='d'else"center=np.array([2.4,0,.65])")
 gl=gl.replace('im=render(idx)','im=render(idx)').replace("st=time.time()","st=time.time()\n if 'OVER' in sys.argv:cam=np.load('over.npy',mmap_mode='r')").replace("t=(idx+delta)/24","t=(idx+delta)/24").replace("im=render(idx)\n","im=(render(idx,-.143).astype(np.uint16)+render(idx,.143)).__floordiv__(2).astype(np.uint8)\n")
 gl=gl.replace("if 'OVER' in sys.argv:cam=np.load('over.npy',mmap_mode='r')","if 'OVER' in sys.argv:cam=np.load('over.npy',mmap_mode='r');sys.argv.remove('OVER')").replace("(base/'frames').mkdir(exist_ok=True)","folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True)").replace("elif sys.argv[1]=='frames':","elif sys.argv[1] in ['frames','top']:").replace("'frames/s%04d.jpg'%idx","str(folder/('s%04d.jpg'%idx))").replace("cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)","cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)")
 gl=gl.replace('vec3 albedo=cd.rgb;', 'vec3 albedo=cd.rgb; if(cd.x>.75)albedo*=1.29;').replace('-.43,-.51,.756','-.55,-.45,.823').replace('float k=max','float k=max').replace('v.z+','v.z+')
 (p/'view.py').write_text(gl,'utf8')
 def call(vals):
  subprocess.run([str(i)for i in vals],stdout=lg,stderr=subprocess.STDOUT,check=True,cwd=p)
 with (p/'record.log').open('wb')as lg:
  if 'draw'not in sys.argv:
   call(['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','-b','--factory-startup','-t','4','--python-exit-code','2','-P','play.py'])
   assert (p/'island.blend').exists()
   tt=plans[k]['times'];ts=sorted(set([*tt,*[round((x+y)*.5,3)for x,y in zip(tt,tt[1:]+[n/24])]]))
   call([sys.executable,'view.py','test','test',*ts])
   if k!='d':call([sys.executable,'view.py','test','over',*tt,'OVER'])
   print('checked',k,flush=True)
  if 'draft'in sys.argv:return
  for layer in (['frames'] if k=='d' else ['frames','top']):
   call([sys.executable,'view.py',layer,'0',n,*(['OVER'] if layer=='top'else [])])
   call(['ffmpeg','-y','-loglevel','error','-framerate',24,'-i',layer+'/s%04d.jpg','-frames:v',n,'-c:v','libx264','-preset','veryfast','-threads',4,'-crf',14,'-pix_fmt','yuv420p','-an','-g',24,'-movflags','+faststart',p/(layer+'.mp4')])
   print('output',k,layer,flush=True)
if __name__=='__main__':
 tasks=[k for k in plans if k in sys.argv] or list(plans)
 with ThreadPoolExecutor(2)as ex:list(ex.map(run,tasks))

