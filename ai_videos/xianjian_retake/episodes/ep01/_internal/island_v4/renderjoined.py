from fullmiddle import *
mid=rd(Z/'middle.json');mix=rd(Z/'mix_plan.json')
n=mix['frames'];t2=mix['start2'];t3=mix['start3']
one=rd(r/'preview.json');three=rd(spring/'preview.json')
sources=[R/one['video'],cut/'_internal/picture.mp4',R/three['video']]
movie=Z/'joinedpicture.mp4'
def master():
 # Use the same frame numbers as the original assembly, including subtitle boundaries.
 patch=Film(Z/'patches')
 specs=[(39,12,(1.45,.26,.78),'第三尊 · 碎石入水'),(68,6,(1.69,.44,.69),'第五尊 · 白尘飞起'),(76,14,(1.2,.37,.6),'将五张灵符包好')]
 spans=[]
 for j,k,crop,title in specs:
  s=mid['items'][j-1];t=s['t'];e=s['end'] if j!=76 else t+1.79
  base=patch.t
  patch.chapter('fix'+str(j),title)
  patch.add(title,st[k],e-t,crop=crop)
  for q,q1,line in mid['subs']:
   if t<=q<e:patch.cue(base+q-t,min(q1,e)-q,line)
  spans.append(dict(offset=round(base*24),at=round(t*24),frames=patch.n-round(base*24),i=j,src=rel(st[k]),sha=sha(st[k]),title=title))
 # Recut the whole water passage so no dissolve can bring a broken guardian back.
 assert all(0<=aa<bb<=patch.t+.001 for aa,bb,_ in patch.words)
 boundary=len(spans)
 clean={85:(R/ori[41]['path'],(1.56,.87,.96),'水面没有动静'),
 86:(R/ori[39]['path'],(1.41,.14,.94),'等水落下'),
 88:(st[9],(1.34,.24,.96),'来时那两片叶子'),
 92:(mist('fork'),(1.90,.39,.90),'盯着水里的倒影'),
 96:(st[7],(1.32,.02,.14),'他退后了几步'),
 97:(mist('fork'),(1.28,.02,.4),'远望阵心'),
 98:(R/ori[50]['path'],(2.12,.196,.92),'最先经过的圆台'),
 100:(st[0],(1.53,.12,.98),'倒换回去'),
 101:(R/ori[47]['path'],(1.55,.12,.86),'叶子将他带回原地'),
 102:(R/ori[41]['path'],(2.3,.65,.76),'让第一片叶子过去'),
 103:(R/ori[48]['path'],(1.39,.1,.52),'等到第二片')}
 start=patch.t
 low=mid['edits'][84]['t'];high=mid['edits'][104]['end']
 for j in range(85,106):
  z=mid['edits'][j-1];file,crop,title=clean.get(j,(R/z['path'],z['crop'],z['title']))
  base=patch.t
  patch.chapter('fix'+str(j),title)
  patch.add(title,file,z['end']-z['t'],crop=crop,blend=0 if j==85 else z['blend'])
  spans.append(dict(offset=round(base*24),at=round(z['t']*24),frames=patch.n-round(base*24),i=j,src=rel(file),sha=sha(file),crop=crop,title=title))
 for q,q1,line in mid['subs']:
  if low<=q<high:patch.cue(start+q-low,q1-q,line)
 assert abs(patch.t-start-high+low)<.02
 # Patch stream is used in the trim ranges only. Keep its frames at full brightness.
 orig=(I/'proof.py').read_text('utf8')
 src=orig[orig.index(' def video(self):'):orig.index(' def finish(')]
 import textwrap
 ns={**globals()};exec(textwrap.dedent(src.replace(',fade=in:0:7,fade=out:{self.n-13}:13','')),ns);ns['video'](patch)
 for piece,info in zip(patch.items,spans):info['image']=piece['image']
 wr(Z/'inserts.json',spans)
 cmd=['ffmpeg','-loglevel','error','-nostdin','-y','-filter_complex_threads','4']
 for p in sources+[patch.o/'picture.mp4']:cmd+=['-threads','2','-i',str(p)]
 filters=['[0:v]trim=end_frame=%d,settb=1/24,setpts=N[a]'%(t2+19),
 '[1:v]settb=1/24,setpts=N[m0]','[2:v]settb=1/24,setpts=N[c]','[3:v]split=4[f0][f1][f2][f3]']
 streams=spans[:boundary]+[dict(spans[boundary],frames=round((high-low)*24))]
 for j,x in enumerate(streams):
  filters+=['[f%d]trim=start_frame=%d:end_frame=%d,settb=1/24,setpts=N+%d[patch%d]'%(j,x['offset'],x['offset']+x['frames'],x['at'],j),
  "[m%d][patch%d]overlay=0:0:eof_action=pass:repeatlast=0:enable='between(n,%d,%d)'[m%d]"%(j,j,x['at'],x['at']+x['frames']-1,j+1)]
 filters+=['[m4]settb=1/24,setpts=N[b]','[a][b]xfade=transition=fade:duration=%.9f:offset=%.9f[ab]'%(19/24,t2/24),'[ab][c]xfade=transition=fade:duration=%.9f:offset=%.9f,format=yuv420p[v]'%(22/24,t3/24)]
 cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-an','-c:v','libx264','-crf','16','-preset','veryfast','-threads','7','-g','36','-progress',str(Z/'progress.txt'),'-pix_fmt','yuv420p','-frames:v',str(n),str(movie)]
 wr(Z/'recipe.json',dict(sources={rel(p):sha(p)for p in sources},fps=24,filters=filters,frames=n,overlap=[19,22],start2=t2,start3=t3,patches=spans))
 subprocess.run(cmd,check=True)
 print('master ready',n,movie.stat().st_size)
if __name__=='__main__':master()
