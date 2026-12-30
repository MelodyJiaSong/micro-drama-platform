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
'b':(10.5,'藤鞭连攻',[0,.69,1.04,1.59,1.96,2.59,3.05,3.45,4.56,5.38,5.81,6.79,7.39,7.83,8.17,8.58,9.58],'大妖现身 第一鞭 挑开 侧扫 俯身躲开 斜架格挡 低藤缠脚 拉倒 挥剑断藤 收脚起身 冲向大妖 劈在叶甲上 迎击 挡开正面一鞭 侧腹挨了一下 连退数步 沉肩站稳'),
'c':(11,'龙卷风与反杀',[0,.87,1.71,2.29,2.72,3.22,4.46,5.11,5.89,6.36,7.28,8.61,8.83,9.55,10.19],'隔空对峙 叶甲张开 脚下风起 蹬地 侧闪 避开风柱中心 风力减弱 叶甲松开 发现露出的主根 冲出掩体 穿过空地 扬剑 斩断主根 大妖倒下 收剑'),
}
notes.update({
'e':(15,'树后识破夹击',[0,1.41,2.8,3.8,4.6,5.375,6.16,7.4,8.17,8.97,9.7,10.78,11.32,12.0,13.12,14.21],'树根边的动静 停在树后 从树侧探看 两只小妖分开 第一只蹬地 架剑挡住 被震回树旁 另一只瞄准他 退到树干后 小妖扑上树皮 从树侧看去 另一只绕过来 守住树侧 拨开第三扑 背靠树根 守住唯一的缺口'),
'f':(15,'树干截鞭',[0,1.37,2.5,3.291,4.15,4.71,5.59,6.49,6.91,7.87,8.65,9.88,10.87,11.94,13.02,14.09],'听见重响 望向林口 大妖从叶后起来 藤尖对准胸口 闪到树后 第一鞭抽在树上 等藤抽回 沿树侧看过去 第二鞭绕树 退回蕨丛 伏低肩膀 藤从叶上扫过 找到伸进来的藤 挥剑逼退它 怪物封住小路 从树根另一侧探出'),
'g':(16,'风咒与反扑',[0,.613,1.541,2.172,2.68,3.44,4.7,5.68,6.576,7.395,8.27,9.054,10.12,11.34,12.535,13.59,14.87],'叶甲向上翻 枯叶在脚边打转 压低重心 滚出风眼 抢到树后 靠树护住头颈 风声达到最强 风势退去 刚探头 怪物再抽一鞭 树干截住长藤 藤沿树侧折进来 架剑向外拨开 贴着树根换边 借高蕨遮住身形 藤打在刚离开的位置 停在第二棵树后'),
'c':(11,'断藤与斩根',[0,.91,1.65,2.34,3.112,3.9,4.63,5.65,6.483,7.18,7.94,8.52,9.05,9.91,10.616],'看见藤尖绕过来 缩身避开 藤卡在树侧 举剑 斩断绷紧的藤 怪物扑出 侧步架开扑击 落地发现叶甲未合 另一条藤卷回来 短挡向下压 踏入空隙 举剑转腰 斩断主根 叶甲失去支撑 收住剑')})
notes={k:notes[k]for k in 'eafbgc'}
plans={k:dict(frames=round(t*24),title=n,times=tm,shots=names.split())for k,(t,n,tm,names)in notes.items()}
for k,d in dict(a=[0,1.425,2.67,3.23,3.875,4.71,5.209,5.81,6.329,6.695,7.34,8.31,9.213,10.34,12.23,13.5],
 b=[0,.81,1.365,2.045,2.63,3.535,4.21,4.82,6.555,7.59,8.06,9.43,10.33,10.909,11.327,11.896,13.19,14.5],
 ).items():
 plans[k]['timing']=d
for k in 'efgc':
 plans[k]['timing']=plans[k]['times']+[notes[k][0]]
plans['b']['shots'][0]='从树下迎击'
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

