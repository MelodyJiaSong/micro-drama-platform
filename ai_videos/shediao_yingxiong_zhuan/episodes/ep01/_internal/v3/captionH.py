"""第一集配音版。镜长和底片保留，按已剪好的表演更新字幕、时地提示与审看片台词。"""
from edition import *
from conform import tt,split_text
import re,math
def mark(studio='studio4',tag='H'):
 root=E/'cue/_internal/v3'/studio
 raw=get(root/'projection.json');lines=get(root/'stamps.json');reel=get(V/'timeline.json')
 assert [d['text']for d in lines]==[u['words']for u in raw['lines']]
 assert len(lines)==207
 def norm(text):return ''.join(re.findall('[一-龥a-zA-Z0-9]',text))
 def parse(t):
  h,m,s=t.split(':');return int(round((float(s)+int(m)*60+int(h)*3600)*24))
 # Chapter locations, card and episode read-in stay on the original first frame of each shot.
 old=(V/'dialogue.ass').read_text('utf8').splitlines()
 header=[l for l in old if not l.startswith('Dialogue:')]
 header=[l.replace('Microsoft YaHei,39,&H00FAFDFF','Microsoft YaHei,36,&H00F0F6FC').replace('1,2,1,2,40,40,41,1','1,1.73,0.8,2,40,40,42,1').replace('Microsoft YaHei,23,&H00AFD8FF','Microsoft YaHei,21,&H00AFD8FF').replace('1,1.1,1,2,40,40,91,1','1,1.12,0.7,2,40,40,86,1')for l in header]
 cards=[x for x in old if x.startswith('Dialogue:')and (',Book,'in x or ',Scene,'in x)]
 assert len(cards)>=17
 subtitles=header+cards
 names=set()
 packet=[];textfile=[];readable=[]
 at={x['sid']:x for x in reel};last_end=0
 hint={'d37_1':['哥？','……哥！'],'e23_1':['铁哥……','铁哥……']}
 # The two calls are intentionally separated on the soundtrack, but the repeated word reads more naturally on a single line.
 for j,d in enumerate(lines):
  a=at[d['sid']];p=d['id'];lit=d['text'];y=d['span']
  voice=next(x for x in raw['lines']if x['id']==p);assert d['text']==voice['words']
  voice0=d['name'];intro=voice0 not in names and voice0 not in ('黑衣人','侍卫','白帽公子','黑衣青年','军士','店伴','道人','段天德')
  if voice0=='段天德'and d['sid']=='d27':intro=True
  if voice0=='丘处机'and d['sid']<'b28':intro=False
  if voice0=='颜烈'and d['sid']<'e32':intro=False
  if intro:names.add(voice0)
  left=a['frame'];right=left+a['frames']
  nxt=lines[j+1]['inF']if j<len(lines)-1 else 18025
  entry=max(left,last_end,math.floor(d['inF']-1.04))
  exit=min(right,math.floor(nxt-1.37),max(entry+21,math.ceil(d['outF']+3.41),voice['exit']-1))
  assert exit-entry>11,(p,lit,entry,exit)
  last_end=exit
  segments=split_text(lit)
  cuts=[entry];cursor=0
  for i,piece in enumerate(segments[:-1]):
   cursor+=len(norm(piece))
   p0,p1=y[cursor-1][3],y[cursor][2]
   turn=round(max(p0-.41,p1-2))
   shortest=min(23,int((exit-entry)/len(segments)))
   cuts.append(max(cuts[-1]+shortest,min(turn,exit-(len(segments)-i-1)*shortest)))
  cuts.append(exit)
  if intro:
   subtitles.append(f'Dialogue: 0,{tt(entry)},{tt(min(exit,entry+61))},Name,,0,0,0,,{{\\fad(50,90)}}{voice0}')
  for s,begin,end in zip(segments,cuts,cuts[1:]):
   assert end-begin>10 and len(s)<=18,(d['id'],s,begin,end)
   title=s.rstrip('，。')
   if len(title)==1 and s.endswith('。'):title=s
   subtitles.append(f'Dialogue: 0,{tt(begin)},{tt(end)},Speak,,0,0,0,,{title}')
   textfile.append(str(len(textfile)+1)+'\n'+tt(begin,1)+' --> '+tt(end,1)+'\n'+title+'\n')
   readable.append(str(len(readable)+1)+'\n'+tt(begin,1)+' --> '+tt(end,1)+'\n'+voice0+'　'+title+'\n')
   packet.append(dict(id=d['id'],speaker=voice0,begin=begin,end=end,title=title))
 assert ''.join(norm(x['title'])for x in packet)==''.join(norm(l['text'])for l in lines)
 for a in reel:
  s=[q for q in lines if q['sid']==a['sid']]
  assert len(s)==len(a['cues'])
  a['cues']=[[r[0],q['text']]for q,r in zip(s,a['cues'])]
  a['text']=' / '.join(x['text']for x in s)
 write(V/('dialogue'+tag+'.ass'),'\n'.join(subtitles)+'\n')
 write(V/('dialogue'+tag+'.srt'),'\n'.join(textfile))
 write(V/('dialogue'+tag+'-cc.srt'),'\n'.join(readable))
 dump(V/('captions'+tag+'.json'),packet)
 dump(V/('timeline'+tag+'.json'),reel)
 print(len(packet),'字幕段',len(cards),'时地与片名',sum(1 for x in subtitles if ',Name,'in x),'人物提示')
 print('最短字幕',sorted([(r['end']-r['begin'],r['id'],r['title'])for r in packet])[:8])
 print('字幕距台词',sorted([(round(q['inF']-next(x['begin']for x in packet if x['id']==q['id']),1),q['id'])for q in lines])[:3])
 print('指纹',sha(V/('dialogue'+tag+'.ass')))
if __name__=='__main__':mark(*sys.argv[1:])
