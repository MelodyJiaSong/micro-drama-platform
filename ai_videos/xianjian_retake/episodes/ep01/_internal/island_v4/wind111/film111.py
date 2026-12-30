from common111 import *
from tools.preview_handoff import check
from mix111 import *
import cv2
d=read(src)
folder=E/'previews/ep03_grove_final111'
pickup=W/'G09B';B=I/'film109';H=I/'guard109'
n=2437;mp=W/'wind-match.mp4'
def prepare():
 clip=pickup/'original.mp4'
 assert sha(clip)==read(pickup/'video.json')['sha']
 print(probe(clip))
 sp.run(['ffmpeg','-v','error','-nostdin','-threads','3','-y','-i',clip,'-vf','fps=24,scale=1280:720:flags=lanczos,setsar=1','-c:v','libx264','-crf','10','-preset','fast','-threads','5','-an',pickup/'fixed.mp4'],check=True)
def cut():
 assert sha(d['video'])==d['sha256']==read(W/'plan.json')['cut']
 assert read(W/'take.json')['conclusion'].lstrip('*').startswith('通过')
 assert sha(pickup/'original.mp4')==read(pickup/'video.json')['sha']
 sel=read(W/'sel.json')
 a,b=2089,2160
 srcs=[read(E/'previews/ep03_grove_guard109/preview.json')['video'],pickup/'lift.mkv',B/'G10/fixed.mp4',B/'G11/fixed.mp4',W/'fall.mp4']
 assert sha(srcs[0])==read(B/'plan.json')['cut']
 assert sha(srcs[4])==read(W/'fall.json')['result']
 assert sha(W/'tail.wav')==read(W/'cry.json')['sha']
 clips=[(0,0,a,1.)]+[tuple(i)for i in sel['ranges']]+[(2,b-2117,166,1.),(3,4,49,1.),(4,2,30,1.),(4,39,120,1.)]
 graph='';labels='';frames=0
 for i,(idx,l,r,rate)in enumerate(clips):
  amount=round((r-l)/rate);frames+=amount
  lab=f'[k{i}]';labels+=lab
  filt=f'[{idx}:v]trim=start_frame={l}:end_frame={r},settb=1/24000,setpts=(PTS-STARTPTS)/{rate},'
  if rate!=1:filt+=f'fps=24,tpad=stop_mode=clone:stop=1,trim=end_frame={amount},'
  if idx==2 and l==8:
   filt+="crop=816:460:x='464-44*n/34':y=116,scale=1280:720:flags=lanczos,"
  graph+=filt+'settb=1/24,setpts=N,setsar=1'+lab+';'
 assert frames==n,(clips,frames)
 graph+=labels+f'concat=n={len(clips)}:v=1:a=0,settb=1/24,setpts=N,format=yuv420p[v]'
 z=sf.read(V/'mix.wav',dtype='float32')[0]
 z[ix(94):]=sf.read(W/'tail.wav',dtype='float32')[0]
 # Keep the original cue, and replace the casting sound while the leaf crown opens.
 lo=a*2000;hi=b*2000
 mask=fade(np.ones((hi-lo,2),'f'),.15,.35)
 lane=sf.read(H/'music.wav',start=lo,stop=hi,dtype='float32')[0]
 f=samples(pickup/'original.mp4')
 native=[]
 for idx,l,r,rate in sel['ranges']:
  q=f[l*2000:r*2000]
  if idx==1:q=sf.read(W/'lift.wav',dtype='float32')[0]
  if idx==2:q=samples(B/'G10/original.mp4')[l*2000:r*2000]
  if rate!=1:
   out=sp.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','atempo='+str(rate),'-ar','48000','-ac','2','-f','f32le','-'],input=q.tobytes(),capture_output=True,check=True)
   q=np.frombuffer(out.stdout,dtype='<f4').reshape(-1,2).copy()
  count=round((r-l)/rate)*2000;q=q[:count]
  if len(q)<count:q=np.pad(q,((0,count-len(q)),(0,0)))
  native.append(fade(q,.022,.025))
 casting=np.concatenate(native)
 casting*=gain(sel['gain']-rms(casting))
 lane+=casting
 put(lane,stock(258),sel['onset'],-30,.014,.075)
 put(lane,stock(101),sel['wind'],-28,.013,.08)
 lane*=gain(-17.65-integrated(lane)['LUFS'])
 protect(lane)
 z[lo:hi]+=mask*(lane-z[lo:hi])
 # Cut on forward weapon travel; remove the second wind-up from the wide camera.
 pos=2356*2000;skip=9*2000;margin=ix(.038)
 w=fade(np.ones((margin*2,2),'f'),2*margin,0)
 cross=(1-w)*z[pos-margin:pos+margin]+w*z[pos-margin+skip:pos+margin+skip]
 z=np.vstack([z[:pos-margin],cross,z[pos+margin+skip:]])
 game=read(W/'cry.json')
 for key in ['attack','cry']:game[key]-=skip/48000
 save(W/'cry-edit.json',game)
 assert len(z)==n*2000
 sf.write(W/'mix.wav',z,48000,subtype='PCM_24')
 sp.run(['ffmpeg','-v','error','-y','-nostdin','-filter_complex_threads','4',*[u for path in srcs for u in ['-threads','3','-i',str(path)]],'-i',str(W/'mix.wav'),'-filter_complex',graph,'-map','[v]','-map','5:a','-c:v','libx264','-crf','14','-threads','7','-preset','veryfast','-pix_fmt','yuv420p','-g','36','-r','24','-c:a','aac','-b:a','256k','-movflags','+faststart',str(mp)],check=True)
 save(W/'final.json',dict(sha=sha(mp),tracks=probe(mp),levels=integrated(samples(mp)),timing=clips,game=read(W/'cry-edit.json'),source={rel(x):sha(x)for x in srcs},settings=sel))
 print(read(W/'final.json')['levels'],probe(mp)['format'],flush=True)
def publish():
 h=sha(mp);tok=h[:12];assert h==read(W/'final.json')['sha']
 assert read(R/read(W/'cut.json')['evidence'])['plan']==sha(W/'final.json')
 assert read(W/'cut.json')['conclusion'].lstrip('*').startswith('通过')
 folder.mkdir(exist_ok=True)
 dest=folder/('film_'+tok+'.mp4');shutil.copyfile(mp,dest)
 d.update(title='第 3 集 · 登岛与林战 · 风咒与枯叶',tagline='正片审看 111 · 送叶起风，迎风硬挡 · 游戏原声',sha256=h,editVersion=tok,video=rel(dest))
 groups=d['seedance']['groups']
 d['seedance']['cutSha256']=h
 d['navigation']=[dict(label='实机 · 施法和怪叫',href='/episode-preview?path='+rel(E/'previews/ep03_spell_game111')),dict(label='接看 · 荷叶渡故事板',href='/episode-preview?path='+rel(E/'previews/ep03_lotus110')+'&audio=1')]
 d['notes']=[dict(title='这一版的两处改动',items=['挡住藤鞭后，叶妖起身、扇叶，风压逼向少年，接回原先的正面格挡。原作中风柱直接罩住角色，电影里多留一步让观众看清方向。','第二刀后叶色褪为灰褐。原作中刀声后 0.36 秒响起的第 186 号音效放在同一位置。落叶与喘息留到收尾。','右侧保留实际送拍的原始提示词。G09 旧转圈已剪掉。G09B 只取起势送叶，G10 沿着风柱移动，画外的少年在下一镜举刀迎击。G12 删去重复蓄力的九帧，调去金色并重混声音。'])]
 g=read(pickup/'manifest.json');g['title']='补拍 · 取扎根送叶段'
 before,after=groups[8:10];before['title']='已拍 · 挡鞭，旧起势已剪掉';after['title']='已拍 · 风柱逼近与硬挡'
 before['suffix']=before['shots'].pop()['text']+'\n'+before['suffix']
 g['suffix']=g['shots'].pop()['text']+'\n'+g['suffix']
 groups.insert(9,g);groups[-1]['title']='已拍 · 横斩与枯落，原片经调色'
 changes={42:('扎根扇叶','大叶妖迎着少年挺起，叶冠向前扇出飞叶。'),43:('风柱逼来','接飞叶冲出画面，泥水被卷起，一道风柱从根前直立，压向画左。'),52:('回身横斩','他蹬地回身，第二刀扫过叶甲。'),53:('一声怪叫','大叶妖发出短促的尖叫，叶甲由深绿转为灰褐，失力塌下。'),54:('枯叶落定','枯叶飘落。少年盯着空地，慢慢放下刀，急促地喘气。')}
 items=d['items'];items[42]['end']=items[43]['t']=read(W/'sel.json')['split']/24
 items[43]['end']=items[44]['t']=2160/24
 d['duration']=n/24
 items[51]['end']=items[52]['t']=2356/24
 items[52]['end']=items[53]['t']=2365/24
 items[53]['end']=items[54]['t']=2391/24
 items[54]['end']=n/24
 for i,(title,note) in changes.items():
  items[i].update(title=f'镜头 {i+1} · '+title,note=note,detail=note,badge='G09B · Seedance 补拍' if i==42 else 'G10 · Seedance 成片' if i==43 else 'G12 · 调色与实机音效')
 assert sum(len(g['shots'])for g in groups)==len(items)==55
 p=folder/'_internal'/tok;p.mkdir(exist_ok=True,parents=True)
 c=cv2.VideoCapture(str(mp),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3]);assert c.get(7)==n
 picks={round((x['t']+x['end'])*12):i for i,x in enumerate(items)}
 for fi,idx in [(2326,50),(2340,51),(2358,52),(2381,53),(2404,54)]:
  del picks[next(t for t in picks if picks[t]==idx)];picks[fi]=idx
 for j in range(n):
  assert c.grab(),j
  if j in picks:
   i=picks[j];path=p/f'still{i+1:02d}.jpg';assert cv2.imwrite(str(path),c.retrieve()[1],[1,94]);items[i]['image']=rel(path)
 c.release()
 print(check(d));save(folder/'preview.json',d);print(tok,flush=True)
if __name__=='__main__':
 if 'prepare'in sys.argv:prepare()
 if 'cut'in sys.argv:cut()
 if 'publish'in sys.argv:publish()
