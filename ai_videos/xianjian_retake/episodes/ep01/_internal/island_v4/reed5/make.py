from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,subprocess,json,shutil
W=Path(__file__).resolve().parent;I=W.parent
ref=I/'spar5/ep1_s33_g1'
a=ref.joinpath('anim.py').read_text('utf8')
base=(a[:a.index('def sword(')]+a[a.index("revolve('ball'"):a.index('def hero(')]).replace('  if str(n).startswith','  if str(n).startswith')
tail=a[a.index('# Generate editable scene'):].replace('ep1_s33_g1','Stunt rehearsal')
notes={
'a':(12.5,'双妖夹击',[0,1.20,2.45,3.07,3.58,4.27,5.01,5.57,6.10,6.75,7.99,8.81,9.49,10.152,11.72],'两只小妖一前一后 占住两边 前面那只伏低蓄力 扑起 架剑格挡 震退 再扑 迎面一刺 第一只倒下 另一只逼近 第二只扑起 错身 回身劈中 第二只倒下 林子里又有动静'),
'e':(15,'一树隔双妖',[0,2.8,4.6,5.375,7.4,8.97,10.78,12.0,13.12],'树根边的动静 两只小妖分开 第一只蹬地 横剑迎第一扑 另一只扑来 借树避开 第一只绕向缺口 横剑再挡 守住树侧'),
'f':(13.5,'大妖起风',[0,1.28,2.54,3.375,4.25,5.5,6.667,7.5,9.73,11.35,12.65],'林中重响 大妖现身 迎面一鞭 横剑挡鞭 叶甲翻开 脚边起风 风压袭来 侧身被掀退 护住头颈 风退起身 盯住伏低的叶甲'),
'c':(10,'扑击与破绽',[0,1.25,2.4583,3.62,4.88,5.54,6.53,7.54,8.25,9.11],'大妖蹬地扑来 越过草尖 横剑卸力 露出主根 藤鞭回扫 挡下追鞭 抢进空隙 转腰 斩断主根 叶甲落地')}
notes={k:notes[k]for k in 'eafc'}
plans={k:dict(frames=round(t*24),title=n,times=tm,shots=names.split())for k,(t,n,tm,names)in notes.items()}
for k,d in dict(a=[0,1.425,2.67,3.23,3.875,4.71,5.209,5.81,6.329,6.695,7.34,8.31,9.213,10.34,12.23,13.5],
 ).items():
 plans[k]['timing']=d
for k in 'efc':
 plans[k]['timing']=plans[k]['times']+[notes[k][0]]
plans['a']['shots'][4]='横剑挡扑'
for k,p in plans.items():assert len(p['times'])==len(p['shots'])==len(p['timing'])-1
(W/'plan.json').write_text(json.dumps(plans,ensure_ascii=False,indent=2),'utf8')
def run(k):
 p=W/k;p.mkdir(exist_ok=True);n=plans[k]['frames']
 code=base.replace('end=276','end='+str(n)).replace("fps=24; end=827","fps=24; end="+str(n))
 code+='\nend='+str(n)+'\n'+'\n'.join((W/(s+'.py')).read_text('utf8') for s in ['forms','action','garden','cyclone','sprint','clash','pursuit','stand','cover','direct'])+'\n'+tail
 code=code.replace('exec((here.parent/"track.py").read_text("utf8"))',(W/'track.py').read_text('utf8'))
 (p/'play.py').write_text(code,'utf8')
 gl=(ref/'gl.py').read_text('utf8').replace("scale=16 if 3.<t<29.64 else 6.3","scale="+('17.' if k=='d'else '10.1')).replace("center=row[8:11]if not 8.16<t<10.57 else a","center=np.array([6.,0.,.5])"if k=='d'else"center=np.array([2.4,0,.65])")
 gl=gl.replace('im=render(idx)','im=render(idx)').replace("st=time.time()","st=time.time()\n if 'OVER' in sys.argv:cam=np.load('over.npy',mmap_mode='r')").replace("t=(idx+delta)/24","t=(idx+delta)/24").replace("im=render(idx)\n","im=(render(idx,-.143).astype(np.uint16)+render(idx,.143)).__floordiv__(2).astype(np.uint8)\n")
 gl=gl.replace("if 'OVER' in sys.argv:cam=np.load('over.npy',mmap_mode='r')","if 'OVER' in sys.argv:cam=np.load('over.npy',mmap_mode='r');sys.argv.remove('OVER')").replace("(base/'frames').mkdir(exist_ok=True)","folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True)").replace("elif sys.argv[1]=='frames':","elif sys.argv[1] in ['frames','top']:").replace("'frames/s%04d.jpg'%idx","str(folder/('s%04d.jpg'%idx))").replace("cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)","cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)")
 gl=gl.replace('vec3 albedo=cd.rgb;', 'vec3 albedo=cd.rgb; if(cd.x>.75)albedo*=1.29;').replace('-.43,-.51,.756','-.55,-.45,.823').replace('float k=max','float k=max').replace('v.z+','v.z+')
 if k=='h':gl=gl.replace('center=np.array([2.4,0,.65])','center=row[8:11]')
 if k=='g':gl=gl.replace('center=np.array([2.4,0,.65])','center=np.array([5.9,0,.65])')
 (p/'view.py').write_text(gl,'utf8')
 def call(vals):
  subprocess.run([str(i)for i in vals],stdout=lg,stderr=subprocess.STDOUT,check=True,cwd=p)
 with (p/'record.log').open('wb')as lg:
  if 'draw'not in sys.argv:
   call(['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','-b','--factory-startup','-t','4','--python-exit-code','2','-P','play.py'])
   assert (p/'island.blend').exists()
   tt=plans[k]['times'];ts=sorted(set([*tt,*[round((x+y)*.5,3)for x,y in zip(tt,tt[1:]+[n/24])]]))
   call([sys.executable,'view.py','test','test',*ts])
   if k in plans:call([sys.executable,'view.py','test','over',*tt,'OVER'])
   print('checked',k,flush=True)
  if 'draft'in sys.argv:return
  for layer in (['frames'] if k in 'hd' else ['frames','top']):
   call([sys.executable,'view.py',layer,'0',n,*(['OVER'] if layer=='top'else [])])
   call(['ffmpeg','-y','-loglevel','error','-framerate',24,'-i',layer+'/s%04d.jpg','-frames:v',n,'-c:v','libx264','-preset','veryfast','-threads',4,'-crf',14,'-pix_fmt','yuv420p','-an','-g',24,'-movflags','+faststart',p/(layer+'.mp4')])
   print('output',k,layer,flush=True)
if __name__=='__main__':
 tasks=[k for k in plans if k in sys.argv] or list(plans)
 with ThreadPoolExecutor(2)as ex:list(ex.map(run,tasks))

