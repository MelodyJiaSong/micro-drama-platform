from spring import *
from updatecard import cut,crop
from role import *
import tempfile
tag=w/'special'
out1=p/'first_meeting_ly45';out2=p/'ep03_island_ly45'
def pic(i):return tag/f'ly45_{i:02}.png'
def split():
 for j,ids in enumerate(blocks):
  f=w/f'm{j:02}.png'
  if not f.exists()or ((f.with_suffix('.jpg')).exists()and all(pic(i).is_file()for i in ids)):continue
  xs,ys=cut(f);print(j,xs,ys)
  for t,i in enumerate(ids):
   x=t%2;y=t//2
   u=min((xs[x+1]-xs[x]-10)//16,(ys[y+1]-ys[y]-10)//9)
   assert u>=40
   crop(f,[16*u,9*u,(xs[x]+xs[x+1]-16*u)//2,(ys[y]+ys[y+1]-9*u)//2],pic(i))
  ff('-i',f,'-vf','scale=650:-2','-q:v',2,f.with_suffix('.jpg'))
def secs(t):
 h,m,s=t.split(':');return int(h)*3600+int(m)*60+float(s)
def stampTime(t):
 ti=round(t*100)
 return f'{ti//360000}:{ti//6000%60:02}:{ti//100%60:02}.{ti%100:02}'
def cues():
 basefile=(spring/'_internal/words.ass').read_text(encoding='utf-8-sig').splitlines()
 intro=[x for x in basefile if not x.startswith('Dialogue:')]
 seq=[]
 for data,offset,indexes in [((i4/'reeds/words.ass').read_text(encoding='utf-8-sig').splitlines(),401/24,blocks[0]),(basefile,167/24,sum(blocks[1:],[]))]:
  for x in data:
   if not x.startswith('Dialogue:'):continue
   z=x.split(',',9)
   a,b=secs(z[1])+offset,secs(z[2])+offset
   for j in indexes:
    r=first['items'][j]
    if max(a,r['t'])>=min(b,r['end']):continue
    if not r.get('subtitle'):continue
    z[1]=stampTime(max(a,r['t']));z[2]=stampTime(min(b,r['end']));z[9]=r['subtitle']
    seq.append((j,','.join(z)))
 print('cues',len(seq),'miss',[(i,first['items'][i]['subtitle'])for i in sum(blocks,[]) if first['items'][i].get('subtitle')and not any(k==i for k,t in seq)])
 txt(tag/'ly45.ass','\n'.join(intro+[s for j,s in seq])+'\n')
def runff(*args):
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y',*map(str,args)],cwd=tag,check=True)
def audioSha(f):
 return cmd('ffmpeg','-loglevel','error','-i',f,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-').decode().strip()
def movie1():
 cues()
 spans=[]
 for j,q in enumerate(first['items']):
  if j in sum(blocks,[]):spans.append((round(q['t']*24),round(q['end']*24),j))
 # Preserve every unchanged frame range, inserting only the revised storyboard stills.
 rows=[];head=0
 for a,b,j in spans:
  if a!=head:rows.append((head,a,None))
  rows.append((a,b,j));head=b
 assert head==4268
 args=[];chain=[];parts=[]
 for k,(a,b,j) in enumerate(rows):
  if j is None:
   args+=['-threads',2,'-ss',f'{a/24:.10f}','-i',root/first['video']]
  else:args+=['-threads',1,'-loop',1,'-framerate','24','-i',pic(j)]
  chain.append(f'[{k}:v]trim=end_frame={b-a},settb=1/24,setpts=N,scale=1280:720,format=yuv420p,setsar=1[v{k}]')
  parts.append(f'[v{k}]')
 chain.append(''.join(parts)+f'concat=n={len(parts)}:v=1:a=0,subtitles=ly45.ass[v]')
 runff(*args,'-i',root/first['video'],'-filter_complex_threads',3,'-filter_complex',';'.join(chain),'-map','[v]','-map',f'{len(rows)}:a','-c:a','copy','-c:v','libx264','-crf',15,'-threads',6,'-preset','veryfast','-g',48,'-movflags','+faststart','short.mp4')
def movie2():
 # Keep the first 12692 frames and use the exact same revised 4268-frame ending.
 runff('-threads',4,'-i',root/whole['video'],'-threads',2,'-i','short.mp4','-filter_complex_threads',3,'-filter_complex','[0:v]trim=end_frame=12692,settb=1/24,setpts=N,setsar=1[a];[1:v]settb=1/24,setpts=N,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]','-map','[v]','-map','0:a','-c:a','copy','-c:v','libx264','-threads',8,'-preset','veryfast','-crf',15,'-g',48,'-movflags','+faststart','long.mp4')
def rewrite(s):
 return s.replace('/first_meeting_zl75','/first_meeting_ly45').replace('/ep03_island_full','/ep03_island_ly45')
def release():
 checks=[]
 for prior,folder,source,skip in [(first,out1,'short',0),(whole,out2,'long',12692)]:
  assert sha(prior['video'])==prior['sha256']
  f=tag/(source+'.mp4')
  streams=probe(f)
  count=4268+skip
  assert int(streams[0]['nb_frames'])==count and all(abs(float(r['duration'])-count/24)<.05 for r in streams)
  assert audioSha(f)==audioSha(prior['video'])
  digest=sha(f);path=folder/f'LY45_{digest[:10]}.mp4';promote(f,path)
  data=copy.deepcopy(prior)
  data.update(video=rel(path),sha256=digest,editVersion=digest[:10],tagline='LY45 定妆 · '+data['tagline'])
  for r in data['navigation']:r['href']=rewrite(r['href'])
  for note in data['notes']:
   note['items']=[v.replace('初遇沿用 ZL75 分镜。','初遇换用 LY45 静态分镜，保留动作段与原声。') for v in note['items']]
  for i,row in enumerate(data['items'][-60:]):
   assert round(row['t']*24)==round(first['items'][i]['t']*24)+skip
   if i in sum(blocks,[]):row['image']=rel(pic(i))
  for i,row in enumerate(data['items']):
   still=root/row['image']
   if not still.is_relative_to(tag):
    copyto=folder/'_internal'/('still_%03d'%i+still.suffix)
    promote(still,copyto);row['image']=rel(copyto)
  data['title']=data['title']+' · LY45 原时长版'
  data['version']=3
  data['part']='ep03'
  save(folder/'preview.json',data)
  timeline=dict(source=prior['sha256'],updated=digest,shots=[dict(start=round(x['t']*24),end=round(x['end']*24),id=x['shot'],chapter=x['chapter'],title=x['title'])for x in data['items']],changed=sum(blocks,[]),audio=audioSha(f),frames=count,reference=sha(src))
  save(folder/'_internal/timeline.json',timeline)
  checks.append(timeline)
  print(folder,count,digest[:10],audioSha(f),flush=True)
 save(w/'special-results.json',checks)
if __name__=='__main__':
 for task in sys.argv[1:]:dict(split=split,cues=cues,movie1=movie1,movie2=movie2,release=release)[task]()
