from rimcasts import *
import numpy as np
def fexec(args,cwd=C):
 subprocess.run(['ffmpeg','-loglevel','error','-y','-nostdin','-filter_threads','2','-filter_complex_threads','2',*map(str,args)],check=True,cwd=cwd)
def header():return (I/'crossing/river.ass').read_text('utf-8-sig').split('Dialogue:')[0]
def render_srt(cuts,folder,name):
 assert all(t<e<=u+.003 for (t,e,_),(u,_,_)in zip(cuts,cuts[1:])),[(x,y)for x,y in zip(cuts,cuts[1:])if x[1]>y[0]]
 def st(t):
  x=round(t*1000);return f'00:{x//60000:02d}:{x//1000%60:02d},{x%1000:03d}'
 (folder/(name+'.srt')).write_text('\n\n'.join(f'{j}\n{st(l)} --> {st(r)}\n{tx}'for j,(l,r,tx)in enumerate(cuts,1))+'\n','utf-8-sig')
 (folder/(name+'.ass')).write_text(header()+''.join(f'Dialogue: 0,{clock(a)},{clock(b)},Main,,0,0,0,,{st}\n'for a,b,st in cuts),'utf-8-sig')
 wr(folder/(name+'.json'),cuts)
def one():
 d=rd(C/'post.json')
 assert sha(mov1)==d['video']==a['sha256']and sha(C/'insert.mkv')==d['sha']
 raw=rd(I/'angles/native/edit.json')['subtitles']
 assert len(raw)==84
 lines=[]
 for j,(l,r,tx)in enumerate(raw,1):
  if j==42: group=[(150.94,'小二。这间客栈，我们包了。'),(r,'除了老板、伙计，其余的人，都请出去。')]
  elif j==50:group=[(188.79,'逍遥，你来得正好。'),(r,'快把门口那个要饭的赶走，别耽误咱们做生意。')]
  elif j==81:group=[(333.77,'老伯，您别逗我了。您还是快走吧，'),(r,'要是给我婶婶知道我拿酒给你喝，准骂人的。')]
  else:group=[(r,tx)]
  assert ''.join(z[1]for z in group)==tx
  for end,word in group:lines.append([l,end,word]);l=end
 render_srt(lines,C,'one')
 assert (C/'one.ass').read_bytes()[:30]==(I/'crossing/river.ass').read_bytes()[:30]
 vf="""[0:v]settb=1/24,setpts=N[orig];[1:v]crop=140:720:140:0,format=yuva420p,settb=1/24,setpts=N+5000[post];[orig][post]overlay=x=1140:y=0:enable='between(n,5000,5190)':repeatlast=0:eof_action=pass,subtitles=one.ass,format=yuv420p[v]"""
 fexec(['-threads',4,'-i',mov1,'-threads',2,'-i','insert.mkv','-filter_complex',vf,'-map','[v]','-an','-sn','-c:v','libx264','-preset','fast','-threads:v',9,'-crf',12,'-g',48,'-r',24,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-progress','picture1.log','picture1.mp4'])
 print('ready',len(lines),sha(C/'picture1.mp4')[:12])
if __name__=='__main__':one()
