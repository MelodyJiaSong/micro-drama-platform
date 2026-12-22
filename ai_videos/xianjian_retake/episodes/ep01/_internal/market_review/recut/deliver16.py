from research16 import *
def write_subtitles(o):
 lines=[]
 for c in o['cues']:
  a,h=c['a'],c['b']
  chunks=[]
  for text in re.findall(r'.+?(?:[，。！、？…]+|$)',c['text']):
   if chunks and len(chunks[-1]+text)<=16:chunks[-1]+=text
   else:chunks.append(text)
  if len(chunks)>1 and len(chunks[-1])<4:chunks[-2:]=[''.join(chunks[-2:])]
  cur=a
  for j,text in enumerate(chunks):
   end=cur+(h-a)*len(text)/len(c['text'])if j<len(chunks)-1 else h
   lines.append(str(len(lines)+1)+'\n'+tc(cur)+' --> '+tc(end)+'\n'+text.rstrip('，。')+'\n\n');cur=end
 (out/'movie.srt').write_text(''.join(lines),'utf8')
def deliver():
 o=read(out/'edit.json');check(o);write_subtitles(o)
 vid=out/'all_raw.mp4';a=out/'all.wav';f=out/'all.mp4';n=o['frames'];dur=n/24
 for name,path in [('picture',vid),('mix',a)]:
  d=read(out/(name+'.json'));assert d['edl']==sha(out/'edit.json') and d['all']==sha(path)
 ff('-i',vid,'-i',a,'-i',out/'movie.srt','-map','0:v:0','-map','1:a:0','-map','2:s:0','-c:v','copy','-c:a','aac','-b:a','256k','-c:s','mov_text','-disposition:s:0','default','-metadata:s:s:0','language=zho','-metadata','title=第二集 · 我也会去','-movflags','+faststart',f)
 st=probe(f);assert int(st[0]['nb_frames'])==n and abs(float(st[0]['duration'])-dur)<.001 and abs(float(st[1]['duration'])-dur)<.024
 assert st[0]['width']==1280 and st[0]['height']==720 and st[0]['avg_frame_rate']=='24/1' and st[2]['codec_name']=='mov_text'
 ff('-xerror','-threads',5,'-i',f,'-map','0:v:0','-map','0:a:0','-f','null','-')
 il,tp=loud(dec(f));print(dur,il,tp,flush=True);assert -18.8<il<-15 and tp<-.7
 rec=dict(sha=sha(f),frames=n,duration=dur,lufs=il,peak=tp,edl=sha(out/'edit.json'),mix=sha(out/'mix.json'),picture=sha(out/'picture.json'),subtitle=sha(out/'movie.srt'),ledger=[ledger(i)['sid']for i in range(5)])
 save(out/'verified_all.json',rec)
if __name__=='__main__':deliver()
