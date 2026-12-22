from scout import *
from difflib import SequenceMatcher
from direction import G
import cv2,numpy as np,soundfile as sf
import re
cv2.setNumThreads(2)
T=I/'cut1';T.mkdir(exist_ok=True);Q=I/'qc';fps=24;sr=48000;B=2000
stems=T/'stems';stems.mkdir(exist_ok=True)
scenes=[(s,j,f'ep1_s{s}_g{j}')for s in G for j in range(1,len(G[s])+1)]
allmeta={**rd(I/'drama/timeline.json'),**rd(I/'battle/timeline.json')}
def norm(t):return re.sub(r'[^一-龥]','',t.replace('10','十').replace('6','六').replace('5','五').replace('1','一'))
def labelranges(z):
 if not z['expected']:return []
 if z['key']=='ep1_s29_g2'and not z.get('asr'):
  return [dict(who=w,text=t,source_a=a,source_b=b,coverage=None,timing='waveform; verify in full mix')for(w,t),(a,b) in zip(z['expected'],[(1,3.91),(4.89,5.94)])]
 if not z.get('asr'):raise ValueError('no ASR '+z['key'])
 w=[(u,x['start'],x['end']) for x in rd(z['asr'])['actual_transcription']['words']for u in norm(x['text'])]
 seq=''.join(i[0]for i in w)
 expected=''.join(norm(x[1])for x in z['expected'])
 ids={m.a+x:m.b+x for m in SequenceMatcher(None,expected,seq,autojunk=False).get_matching_blocks()for x in range(m.size)}
 lines=[];k=0
 for who,text in z['expected']:
  chars=norm(text);corr=[ids[i]for i in range(k,k+len(chars))if i in ids];k+=len(chars)
  if not corr:print('missing',z['key'],who,text);continue
  lines.append(dict(who=who,text=text,source_a=w[corr[0]][1],source_b=w[corr[-1]][2],coverage=round(len(corr)/len(chars),3)))
 if z['key']=='ep1_s23_g1':
  assert lines[1]['who']=='李逍遥' and lines[1]['coverage']<.1
  if (I/'adr23/fit.json').exists():
   q=rd(I/'adr23/fit.json');lines[1].update(source_a=q['a'],source_b=q['b'],coverage=1.,adr=True)
  else:lines.pop(1)
 return lines
def trim(s,j,n,z):
 # timings are frame numbers; preserve the last word, pauses for replies and the gesture following speech.
 head,end={(25,2):(7,n),(27,2):(0,342),(28,2):(8,n),(29,1):(0,167),(30,2):(0,n),(31,1):(3,n-3),(31,2):(0,n-2),(38,1):(6,n-1),(39,1):(0,572),(40,1):(10,n),(42,1):(0,n-7),(43,1):(4,n)}.get((s,j),(0,n))
 if (s,j)==(23,1)and not (I/'adr23/fit.json').exists():return [(0,149),(180,n)]
 if (s,j)==(36,1):return [(0,65),(113,188),(226,n)]
 if (s,j)==(37,1):return [(0,176),(203,289),(390,n)]
 if (s,j)==(27,2):return [(0,224),(245,288),(224,245),(288,end)]
 return [(head,end)]
def transition(s,j):
 return {(24,1):4,(25,1):6,(26,1):4,(28,1):8,(28,2):6,(29,1):8,(30,1):7,(31,1):11,(31,2):6,(32,1):5,(34,1):8,(36,1):5,(37,1):5,(38,1):8,(39,1):4,(41,1):12,(42,1):8,(43,1):5}.get((s,j),0)
def timeline(allow=False):
 entries=[];count=0;chapters=[];lines=[];total=0;markers=[]
 for s,j,k in scenes:
  p=Q/k/'state.json'
  if not p.exists():
   if allow:continue
   raise ValueError('missing '+k)
  z=rd(p);n=int(z['duration']*fps)
  if allow and z['expected']and not z.get('asr') and z['key']!='ep1_s29_g2':continue
  ls=labelranges(z);ranges=trim(s,j,n,z)
  seq=[i for a,b in ranges for i in range(a,b)]
  if (s,j)==(43,2):seq+=([n-1]*25)
  ov=transition(s,j)if entries else 0
  if ls:
   ov=min(ov,max(0,int((ls[0]['source_a']-ranges[0][0]/24)*24)-1))
   if lines and entries:ov=min(ov,max(0,round(count-lines[-1]['b']*24)-1))
  start=count-ov
  for l in ls:
   a,b=round(l['source_a']*24),round(l['source_b']*24)-1
   if not a in seq or not b in seq:raise ValueError((k,a,b,'speech trim'))
   l.update(a=(start+seq.index(a))/24,b=(start+seq.index(b)+1)/24,key=k,scene='s%d'%s)
   assert l['a']<l['b']
   lines.append(l)
  count=start+len(seq)
  h=next(x for x in O['chapters']if x['id']=='s%d'%s)
  if not chapters or chapters[-1]['id']!=h['id']:chapters.append(dict(id=h['id'],title=h['title'],t=start/24))
  v=allmeta[k];m=[x for x in O['items']if x['chapter']==h['id']and x['shot']in v['shots']]
  ct=Q/k/'cuts.json';cuts=rd(ct)['cuts']if ct.exists()else []
  borders=sorted(set([seq.index(a) for a in cuts if a in seq]+[seq.index(a)for a,b in ranges]))
  for i,item in enumerate(m):
   goal=round(len(seq)*(item['t']-m[0]['t'])/(m[-1]['end']-m[0]['t']))
   if i and item.get('speakers'):
    cue=next((l for l in ls if l['text']and l['text'] in item.get('subtitle','')),None)
    if cue:goal=round(cue['a']*24)-start
   near=min(borders,key=lambda z:abs(z-goal))
   if i and abs(near-goal)<=11:goal=near
   goal=min(len(seq)-(len(m)-i)*8,max(goal,markers[-1]['frame']-start+8))if i else 0
   markers.append(dict(frame=start+goal,key=k,shot='s%d_'%s+item['shot'],chapter=h['id'],title='S%d · '%s+item['title'],detail=item['detail'].split('｜')[0]))
  entries.append(dict(key=k,path=z['path'],sha=z['sha'],start=start,end=count,overlap=ov,segments=ranges,hold=(25 if (s,j)==(43,2) else 0),markers=[x['shot']for x in m]))
 for i,m in enumerate(markers):m['stop']=markers[i+1]['frame']if i+1<len(markers)else count
 if not allow:assert len(entries)==31 and len(chapters)==21 and len(markers)==140
 return dict(entries=entries,frames=count,lines=lines,chapters=chapters,markers=markers)
def subs(o):
 def ct(t):
  ticks=round(t*100);return '%d:%02d:%02d.%02d'%(ticks//360000,ticks//6000%60,ticks//100%60,ticks%100)
 raw="""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Microsoft YaHei,38,&H00F9FBFF,&H00FFFFFF,&H200E0C09,&H83000000,0,0,0,0,100,100,1,0,1,2.1,1,2,38,38,43,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
 sub=[]
 for m in o['lines']:
  a=m['a'];b=m['b'];v=m['text']
  parts=['']
  for piece in re.findall(r'[^。！？，、…]+[。！？，、…]*',v):
   if len(parts[-1]+piece)>16 and len(parts[-1])>3:parts.append(piece)
   else:parts[-1]+=piece
  for phrase in parts:
   e=a+(b-m['a'])*len(phrase)/max(len(v),1)
   sub.append(dict(a=a,b=e,text=phrase.strip('，。')));a=e
 for i,m in enumerate(sub):
  start=max(0,m['a']-.04)
  end=min(max(m['b']+.10,start+.74),sub[i+1]['a']-.052 if i+1<len(sub) else o['frames']/24)
  raw+=f"Dialogue: 0,{ct(start)},{ct(end)},Main,,0,0,0,,{m['text']}\n"
 (T/'zh.ass').write_text(raw,'utf-8-sig');wr(T/'subtitles.json',sub)
if __name__=='__main__':
 e=timeline(True);print('groups',len(e['entries']),'lines',len(e['lines']));print([(x['key'],x['text'],x['coverage'])for x in e['lines'] if (x['coverage'] or 0)<.82])
