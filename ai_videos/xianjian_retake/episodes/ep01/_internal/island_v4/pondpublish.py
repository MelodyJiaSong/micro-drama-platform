from springcut import *
from collections import Counter
def execute(command):
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y']+command,cwd=here,check=True)
def sound_edit():
 # The original dialogue, original score, game effects and existing footsteps are editorial source tracks.
 off=st3*2000;n=round(om['duration']*24)
 before=track(I/'assembly/final.m4a')[:n*2000]
 def sample(j):return off+j*2000
 l=sample(1678);r0=sample(finish);r1=sample(end)
 y=np.zeros(((n+added)*2000,2),'float32');y[:l]=before[:l];y[r1:]=before[r0:]
 y[l-14880:l]*=np.linspace(1,.16,14880)[:,None]
 y[r1:r1+4800]*=np.linspace(.04,1,4800)[:,None]
 def lay(x,pos,length,v=1,fade=.07):
  s=x[:round(length*sr)].copy();ix=sample(pos);y[ix:ix+len(s)]+=v*edge(s,fade)
 # Hold the cut quiet before the first strike, then follow each game cue in order.
 effects=track(work/'game.wav')
 lay(effects[round(sr*(1397290-1388428)/1e3):],first,10.77,.58,.013)
 amb=track(R/q['shots'][9]['path'])
 lay(amb[round(.28*sr):],1667,5.7,.21,.45)
 lay(amb[round(5.7*sr):],1788,3.57,.18,.30)
 lay(before[sample(1744):sample(1774)],1879,1.13,.51,.11)
 delta=added-42
 lay(before[sample(1775):sample(finish)],1775+delta,(finish-1775)/24,1,.104)
 reveal=plans[-1]['first']
 assert reveal>first+round((times[-1]-times[0])*.024)
 lay(effects[int((1407513-1388428)*48):],reveal,1.8,.095,.14)
 lay(amb[round(4.64*sr):],end-86,4.4,.19,.51)
 y*=min(1,.90/np.max(np.abs(y)))
 sf.write(here/'master.wav',y,sr,subtype='PCM_24')
 sf.write(here/'spring.wav',y[off:],sr,subtype='PCM_24')
 wr(here/'audiolog.json',dict(base=sha(I/'assembly/final.m4a'),game=sha(work/'game.wav'),events=hits,reveal=reveal,voiceShift=delta,added=added,frames=n+added))
def assemble(raw,name,offset):
 n=round(raw['duration']*24);a=start+offset;b=finish+offset
 p=R/raw['video'];assert sha(p)==raw['sha256']
 # The new reel replaces only the changed frames. All other scenes retain their time relative to the edit.
 f=f'[0:v]trim=end_frame={a},settb=1/24,setpts=N[v1];[1:v]settb=1/24,setpts=N[v2];[0:v]trim=start_frame={b},settb=1/24,setpts=N[v3];[v1][v2][v3]concat=n=3:v=1:a=0,format=yuv420p[v]'
 tmp=here/(name+'_stage.mp4')
 execute(['-threads','3','-i',p,'-threads','2','-i','pondcut.mp4','-i',name+'.wav','-filter_complex_threads','3','-filter_complex',f,'-map','[v]','-map','2:a','-c:v','libx264','-crf','15','-preset','veryfast','-threads','7','-g','36','-c:a','aac','-b:a','224k','-movflags','+faststart','-progress',name+'.txt',tmp])
 pr=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_entries','stream=codec_name,nb_frames,width,height,duration,r_frame_rate:format=duration',tmp]))
 assert int(pr['streams'][0]['nb_frames'])==n+added and all(abs(float(z['duration'])-(n+added)/24)<.003 for z in pr['streams']),pr
 wr(here/(name+'_probe.json'),pr)
 print(name,n+added,pr['format'],flush=True)
def install(prior,folder,name,offset):
 import copy
 previous=rd(folder/'preview.json')
 assert previous['sha256'] in (prior['sha256'],sha(here/(name+'_stage.mp4'))) or previous.get('springCut')==2
 movie=here/(name+'_stage.mp4');rev=sha(movie);out=folder/('Creek_'+rev[:10]+'.mp4')
 if not out.exists():shutil.copy2(movie,out)
 assert sha(out)==rev
 z=copy.deepcopy(prior);z['video']=rel(out);z['sha256']=rev;z['springCut']=2;z['editVersion']=rev[:10];z['duration']+=added/24
 z['items']=[];z['navigation']=previous['navigation'];backlink(z)
 portrait=folder/'_internal'/rev[:10];portrait.mkdir(exist_ok=True)
 roll=rd(here/'pondplan.json');assert roll['end']==end and roll['added']==added and roll['sha']==sha(here/'pondcut.mp4')
 outitems=z['items']
 for h in prior['items']:
  if round(h['end']*24)<=offset+start:outitems.append(copy.deepcopy(h))
 for j,a in enumerate(roll['shots']):
  key=items[a['idx']]['chapter'];frame=portrait/('p%02d.jpg'%j);shutil.copy2(here/f'reed{j}.jpg',frame)
  d=dict(shot='',title=a['title'],chapter=key,detail=a['detail'],note=a['detail'],subtitle=a['sub'],image=rel(frame),t=(a['first']+offset)/24,end=(a['last']+offset)/24,badge='%.2f 秒'%((a['last']-a['first'])/24))
  outitems.append(d)
 for h in prior['items']:
  if round(h['t']*24)>=offset+finish:
   x=copy.deepcopy(h);x['t']=(round(h['t']*24)+added)/24;x['end']=(round(h['end']*24)+added)/24
   outitems.append(x)
 ids=Counter()
 for j,x in enumerate(outitems):
  c=x['chapter'];ids[c]+=1
  if c in ['s38','s39','s40']:
   x['shot']='st'+str(ids[c]);x['title']=c.upper()+' · '+x['shot']+' · '+(x['title'].split(' · ',2)[2]if x['title'].startswith(c.upper()+' · st')else x['title'])
  if j:assert abs(outitems[j-1]['end']-x['t'])<.001,(j,x)
  assert (R/x['image']).exists()
 assert abs(z['duration']-outitems[-1]['end'])<.001
 for c in z['chapters']:
  c['t']=next(x['t'] for x in outitems if x['chapter']==c['id'])
  if c['id']=='s40':c['title']='S40 · 七声追雷'
 z['tagline']='泉边修订版 · 岸上留衣，水边问药。雷声追到脚下，求饶后才见到灵儿。' if name=='spring'else'修订有声预览 · 救婶、林战、六尊石像和桃花泉初遇。可从「实机素材」对照追雷的先后和节奏。'
 notes=['灵儿沐浴用岸边衣物、木瓢、发梢、眼神和水面交代。逍遥放下衣物走远后，她才取回。','初遇沿用 ZL75 分镜。七次雷声依照泉边的原游戏时点剪入，游戏中的移动用现有视频、环境和分镜预演。战斗菜单的雷咒单独留在素材页。','保留原有对白与音乐，心声暂用字幕。尚未重拍。']
 if name=='master':notes=['林战仍为实速白模。迷宫从试踩荷叶到原路返回，保留完整破阵过程。']+notes
 z['notes']=[dict(title='本版说明',items=notes)]
 capture=rd(work/'evidence.json')
 v=dict(baseVideo=prior['video'],baseHash=prior['sha256'],updated=rev,changed=roll,frames=round(z['duration']*24),gameReview=rel(dest),gameHash=capture['sha'],music=rd(here/'audiolog.json'),shots=[dict(start=round(x['t']*24),end=round(x['end']*24),id=x['shot'],chapter=x['chapter'],title=x['title'])for x in outitems])
 if name=='master':
  journal=folder/'_internal/timeline.json';oldtl=here/'timeline_before.json'
  if not oldtl.exists():shutil.copy2(journal,oldtl)
  v['previous']=rel(oldtl);v['parts']=[dict(id=k,frame=at,end=e)for k,at,e in [('rescue',0,4519),('puzzle',4519,st3),('meeting',st3,v['frames'])]]
  v['fps']=24;wr(journal,v)
  for f in ['spotcheck.json','reelcheck.json']:
   if (folder/'_internal'/f).exists():shutil.copy2(folder/'_internal'/f,here/('before_'+f))
 wr(portrait/'cut.json',v);wr(folder/'_internal/probe.json',rd(here/(name+'_probe.json')))
 tmp=folder/'_internal'/('candidate_'+rev[:10]+'.json');wr(tmp,z);tmp.replace(folder/'preview.json')
 print('on page',rel(out),len(outitems),z['duration'],flush=True)
if __name__=='__main__':
 if 'render'in sys.argv:
  sound_edit();assemble(old,'spring',0);assemble(om,'master',st3)
 if 'publish'in sys.argv:
  install(old,spring,'spring',0);install(om,root,'master',st3)
