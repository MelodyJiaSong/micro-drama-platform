from common110 import *
from tools.preview_handoff import check
import numpy as np,soundfile as sf,cv2
sys.path.insert(0,str(I/'film108'));from mix108 import samples,integrated,gain,ix,fade,env,rms
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
d=read(src);folder=E/'previews/ep03_grove_final110';folder.mkdir(exist_ok=True)
start=2328;cutin=2;finish=120
n=start+finish-cutin
mp=W/'double.mp4'
def cut():
 assert sha(d['video'])==d['sha256']==read(W/'plan.json')['cut']
 assert read(W/'take.json')['conclusion'].lstrip('*').startswith('通过')
 assert sha(W/'G12/original.mp4')==read(W/'G12/video.json')['sha']
 prefix=sf.read(V/'final.wav',dtype='float32',stop=start*2000)[0]
 z=samples(W/'G12/original.mp4')[cutin*2000:finish*2000]
 print('native',integrated(z))
 env(z,[(0,-3.2),(.24,0),(.64,1.4),(1.24,0),(1.56,1.8),(1.85,1.1),(2.1,.3),(3.0,0),(3.46,1.8),(4.9,2)],True)
 song=D/'_internal/music/original/037.wav';a=read(I/'film108/mix.json');assert sha(song)==a['source'][rel(song)]
 score=samples(song);t=(len(prefix)-ix(a['attack']))%ix(33.671)
 bed=score[t:t+len(z)].copy()
 bed*=gain(-24.8-rms(score));env(bed,[(0,-.5),(.34,-2),(1.3,-3.5),(1.65,-7.6),(2.12,-10),(2.8,-18),(3.3,-40),(3.5,-90)],True)
 y=bed+z;print('before',integrated(y))
 y*=gain(-17.7-integrated(y)['LUFS'])
 m=maximum_filter1d(np.max(abs(y),axis=1),ix(.037))
 v=gaussian_filter1d(np.minimum(1.,.77/np.maximum(m,.00001))[::48],sigma=4)
 y*=np.interp(np.arange(len(y)),np.arange(len(v))*48,v)[:,None]
 audio=np.concatenate([fade(prefix,0,.009),fade(y,.013,.18)])
 assert len(audio)==n*2000
 sf.write(W/'mix.wav',audio,48000,subtype='PCM_24')
 graph='[0:v]trim=end_frame=2117,settb=1/24,setpts=N,setsar=1[a];[1:v]trim=end_frame=166,settb=1/24,setpts=N,setsar=1[b];[2:v]trim=start_frame=4:end_frame=49,settb=1/24,setpts=N,setsar=1[c];[3:v]trim=start_frame=2:end_frame=120,settb=1/24,setpts=N,setsar=1[e];[a][b][c][e]concat=n=4:v=1:a=0,settb=1/24,setpts=N,format=yuv420p[v]'
 sources=[read(E/'previews/ep03_grove_guard109/preview.json')['video'],V/'G10/fixed.mp4',V/'G11/fixed.mp4',W/'G12/fixed.mp4']
 assert sha(sources[0])==read(V/'plan.json')['cut']
 sp.run(['ffmpeg','-v','error','-nostdin','-y','-filter_complex_threads','4',*[u for path in sources for u in ['-threads','3','-i',str(path)]],'-i',str(W/'mix.wav'),'-filter_complex',graph,'-map','[v]','-map','4:a','-c:v','libx264','-crf','14','-threads','7','-preset','veryfast','-pix_fmt','yuv420p','-g','36','-r','24','-c:a','aac','-b:a','256k','-movflags','+faststart',str(mp)],check=True)
 save(W/'final.json',dict(sha=sha(mp),tracks=probe(mp),levels=integrated(samples(mp)),tail=integrated(y),timing=[2117,166,45,118],source={rel(x):sha(x)for x in sources}))
 print(read(W/'final.json')['levels'],probe(mp)['format'],flush=True)
def publish():
 h=sha(mp);tok=h[:12];assert h==read(W/'final.json')['sha']
 dest=folder/('film_'+tok+'.mp4');shutil.copyfile(mp,dest)
 d.update(duration=n/24,title='第 3 集 · 登岛与林战 · 两次交锋',tagline='正片审看 110 · 先跃劈，再横斩 · Seedance 同期声与原作配乐',sha256=h,editVersion=tok,video=rel(dest))
 d['seedance']['cutSha256']=h
 d['navigation']=[dict(label='取材 · 原作暴击',href='/episode-preview?path='+rel(E/'previews/ep03_guard_game109')),dict(label='对照 · 上一版一击',href='/episode-preview?path='+rel(src.parent)+'&scene=s33&shot=st7')]
 d['notes']=[dict(title='林战收尾',items=['G11 原片只取跳起和第一刀受阻，舍弃原来倒地的部分。右侧保留实拍时的完整提示词，用于对照原始素材。','G12 从藤梢反抽接起。看到叶心亮起才是第二刀，之后让声音落回林子。'])]
 group=read(W/'G12/manifest.json');group['title']='已拍 · 藤蔓反扑与第二刀'
 d['seedance']['groups'][-1]['title']='已拍 · 第一刀，舍去原片倒地段'
 d['seedance']['groups'].append(group)
 des=[('第一刀受阻','青年跃劈落地，刀压住叶甲，大妖仍然站着。'),('藤蔓反抽','卷须横抽，他矮身让过，把刀抽回来。'),('回身横斩','少年蹬地发力，双手横斩。刃口穿过叶心，金光从命中处炸开。'),('叶甲崩解','亮光沿叶脉裂开，叶妖向内塌落，泥水溅起。'),('余光散尽','两秒留给余光和碎叶，李逍遥没有再砍，垂刀喘息。')]
 d['items']=d['items'][:50];edges=[2322,start,start+30,start+49,start+72,n]
 for i,(title,note)in enumerate(des):
  d['items'].append(dict(chapter='s33',shot='st'+str(11+i),title='镜头 '+str(51+i)+' · '+title,t=edges[i]/24,end=edges[i+1]/24,note=note,detail=note,badge=('G11' if i==0 else 'G12')+' · Seedance 成片',referenceUse='review-only',subtitle=''))
 p=folder/'_internal'/tok;p.mkdir(exist_ok=True,parents=True)
 c=cv2.VideoCapture(str(mp),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3]);assert c.get(7)==n
 picks={round((x['t']+x['end'])*12):i for i,x in enumerate(d['items'][:50])}
 picks.update({2326:50,2340:51,2367:52,2390:53,2413:54})
 for j in range(n):
  assert c.grab(),j
  if j in picks:
   i=picks[j];path=p/f'still{i+1:02d}.jpg';assert cv2.imwrite(str(path),c.retrieve()[1],[1,94]);d['items'][i]['image']=rel(path)
 c.release()
 print(check(d));save(folder/'preview.json',d);print(tok,flush=True)
if 'cut'in sys.argv:cut()
if 'publish'in sys.argv:publish()
