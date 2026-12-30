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
'd':(12,'荷池迷宫',[0,2.39,4.53,6.8,9.64],'走到堤边 驻足看水 目光落在荷叶上 越肩抬高 望向迷宫深处')}
notes.update({
'e':(15,'合围',[0,1.62,3.06,4.23,5.375,6.112,7.43,8.47,9.048,10.17,11.23,12.015,13.13,14.27],'低着身子进空地 看见前后两只 向斜前试一步 小妖起扑 抬剑弹开 斜向抢位 看见另一只从侧面靠近 蹬地 让它扑空 回头找第一只 被夹在两条路之间 卸力拨开 沿外侧撤步 重新对准两只小妖'),
'f':(15,'试探',[0,1.38,2.45,3.14,4.125,4.78,6.135,6.84,7.531,8.49,9.064,9.87,10.91,11.77,12.816,13.78,14.57],'循声前行 林后有动静 叶甲升起 急停回撤 藤鞭抽向原位 贴着藤侧面跑近 迎面一鞭 挡开 低藤贴地过来 跃过横扫 落地屈膝 试探叶甲 闪出反击范围 俯身避过 拉开间距 绕回另一面 沉肩防备'),
'g':(16,'封路',[0,.82,1.76,2.83,3.42,4.16,5.09,5.53,6.24,7.23,7.73,8.37,9.79,10.581,11.62,12.35,13.27,14.45,15.38],'侧腹吃痛 看向林中小径 沿空隙奔跑 绕开第一道拦截 从怪物旁边穿过 大妖跃起 抢先封路 逍遥刹住 转身急退 藤梢从背后追上 俯身躲开 从低处换边 用剑拨开追击 藤影重新逼近 看清抽打的位置 突然变向 大妖落回空地 拉开施法距离 重心落到后脚'),
'h':(25,'循水穿林',[0,1.465,3.263,5.748,7.69,9.93,12.38,14.46,16.396,18.842,20.574,22.862,24.25],'离开战圈 绕过倒下的叶甲 护着侧腹往前走 缓过一口气 枝叶间有水声 循声转弯 看脚下的湿石 脚步加快 穿过狭口 树林渐稀 顺石壁绕过去 脚下换成石板 远处光线变亮')})
notes={k:notes[k]for k in 'eafbgchd'}
plans={k:dict(frames=round(t*24),title=n,times=tm,shots=names.split())for k,(t,n,tm,names)in notes.items()}
for k,d in dict(a=[0,1.425,2.67,3.23,3.875,4.71,5.209,5.81,6.329,6.695,7.34,8.31,9.213,10.34,12.23,13.5],
 b=[0,.81,1.365,2.045,2.63,3.535,4.21,4.82,6.555,7.59,8.06,9.43,10.33,10.909,11.327,11.896,13.19,14.5],
 c=[0,1.2,2.34,3.217,3.771,4.54,6.095,7.32,8.7,9.446,10.64,12.279,12.58,13.464,14.74,16],d=notes['d'][2]+[12]).items():
 assert len(d)==len(plans[k]['shots'])+1==len(plans[k]['times'])+1
 plans[k]['timing']=d
for k in 'efgh':
 plans[k]['timing']=plans[k]['times']+[notes[k][0]]
(W/'plan.json').write_text(json.dumps(plans,ensure_ascii=False,indent=2),'utf8')
def run(k):
 p=W/k;p.mkdir(exist_ok=True);n=plans[k]['frames']
 code=base.replace('end=276','end='+str(n)).replace("fps=24; end=827","fps=24; end="+str(n))
 code+='\nend='+str(n)+'\n'+'\n'.join((W/(s+'.py')).read_text('utf8') for s in ['forms','action','garden','cyclone','sprint','passage','clash','pursuit','direct'])+'\n'+tail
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
   if k not in 'hd':call([sys.executable,'view.py','test','over',*tt,'OVER'])
   print('checked',k,flush=True)
  if 'draft'in sys.argv:return
  for layer in (['frames'] if k in 'hd' else ['frames','top']):
   call([sys.executable,'view.py',layer,'0',n,*(['OVER'] if layer=='top'else [])])
   call(['ffmpeg','-y','-loglevel','error','-framerate',24,'-i',layer+'/s%04d.jpg','-frames:v',n,'-c:v','libx264','-preset','veryfast','-threads',4,'-crf',14,'-pix_fmt','yuv420p','-an','-g',24,'-movflags','+faststart',p/(layer+'.mp4')])
   print('output',k,layer,flush=True)
if __name__=='__main__':
 tasks=[k for k in plans if k in sys.argv] or list(plans)
 with ThreadPoolExecutor(2)as ex:list(ex.map(run,tasks))

