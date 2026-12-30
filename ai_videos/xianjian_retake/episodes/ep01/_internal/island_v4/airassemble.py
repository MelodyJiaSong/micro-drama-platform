from airnav import *
def mix_full():
 n=17594
 before,s=sf.read(I/'island_release/master_door.wav',dtype='float32')
 assert len(before)==16960*B
 v=wav(W/'wind.mp4')[:930*B]
 spring,s=sf.read(W/'pond.wav',dtype='float32')
 stream=np.zeros((n*B,2),'f')
 def roll(seg,x,l,r):
  n=len(seg);a=x*B;stream[a:a+n]+=edge(seg,l,r)
 roll(before[:3911*B],0,.01,.41)
 roll(v,3905,.24,.43)
 roll(before[(4417-9)*B:12692*B],4835-9,.54,.01)
 roll(spring,13110,.01,.03)
 # Underlay existing wind at the first boundary and water as he reaches the shore.
 for path,offset,pos,len_s,lv in [('31_g1',.47,161.63,2.18,-30),('38_g1',2.22,200.54,2.25,-30)]:
  y=wav(files[path])[round(offset*sr):round((offset+len_s)*sr)]
  roll(y,round(pos*24),.53,.65) if False else roll(y*gain(y,lv),round(pos*24),.53,.65)
 stream*=min(1,.931/np.max(np.abs(stream)))
 sf.write(W/'joined.wav',stream,sr,subtype='PCM_24')
def assemble():
 m=rd(meet/'preview.json');a=rd(ash/'preview.json')
 assert sha(W/'spring.mp4')==m['sha256'] and sha(W/'wind.mp4')==a['sha256'] and sha(f0['video'])==f0['sha256']
 mix_full()
 target=W/'combined.mp4'
 graph='[0:v]trim=end_frame=3905,settb=1/24,setpts=N[u];[1:v]settb=1/24,setpts=N[v];[0:v]trim=start_frame=4417:end_frame=12692,settb=1/24,setpts=N[w];[2:v]settb=1/24,setpts=N[z];[u][v][w][z]concat=n=4:v=1:a=0,format=yuv420p[out]'
 run(['-threads','4','-i',R/f0['video'],'-threads','2','-i','wind.mp4','-threads','2','-i','spring.mp4','-i','joined.wav','-filter_complex',graph,'-map','[out]','-map','3:a','-c:v','libx264','-threads',7,'-g',36,'-crf','15','-preset','veryfast','-c:a','aac','-b:a','224k','-movflags','+faststart','-progress','combined.txt',target])
 timeline=[]
 def section(rows,offset):
  for x in rows:
   it=copy.deepcopy(x)
   for f in ('t','end'):it[f]=(round(it[f]*24)+offset)/24
   timeline.append(it)
 section(f0['items'][:38],0)
 section(a['items'],3905)
 section(f0['items'][62:172],418)
 section(m['items'],13110)
 assert round(timeline[-1]['end']*24)==17594 and len(timeline)==238
 titles={x['id']:x['title']for q in [f0,m,a]for x in q['chapters']}
 voiced=rd(ash/'_internal/sources.json')['voiced']
 publish(whole,target,timeline,'第 3 集 · 仙灵岛｜风咒与初遇','LY45 新版分镜 · 林战 38.75 秒，留出六句心声。观众先看见桃花泉边的衣物，再听见她出声。',titles,['林战用白模预演。风从叶妖身前成形，逍遥只能用刀挡和躲。'+('心声已配音。' if voiced else '六句独白暂用字幕预留时间，音乐与动作同期声已铺好。'),'桃花泉初遇用 LY45 正、侧脸与新全身造型。木瓢、湿发与水声交代沐浴，目光和质问分开，七声雷依实机间隔落下。','本版为混合预览，包含已拍片段、动作白模和有声故事板。分镜画面仅供审看。'],[('游戏实机 · 林战与风咒',lit),('游戏实机 · 追雷与雷咒',game),('游戏实机 · 荷叶阵',P/'ep04_lotus_cinema'),('林战 · 动作白模',ash),('初遇 · LY45',meet),('上一版完整预览',P/'ep03_island_full')])
 wr(whole/'_internal/timeline.json',dict(source=f0['sha256'],fight=a['sha256'],spring=m['sha256'],output=sha(target),voice=voiced,frames=17594,edits=[[0,3905],[3905,4835],[4835,13110],[13110,17594]],hits=[x+13110 for x in rd(meet/'_internal/edits.json')['hits']],items=timeline))
 feature()
if __name__=='__main__':assemble()
