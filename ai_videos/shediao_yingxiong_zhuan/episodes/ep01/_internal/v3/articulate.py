"""对白时间窗内的汉字 → 下颌、双唇和嘴角表演草排。只供动画，不是语音合成，也没有使用人声录音。"""
from edition import *
from pypinyin import lazy_pinyin,Style
import numpy as np,math
def visemes(item):
 text=item['words']
 # Dialogue editor's durations. Keep a final hold for reaction and breath.
 def maptext(key):
  return lazy_pinyin(text,style=key,errors=lambda a:list(a),strict=False)
 initial=maptext(Style.INITIALS);final=maptext(Style.FINALS);syllable=maptext(Style.NORMAL)
 assert len(syllable)==len(initial)==len(final)==len(text)
 track=[]
 for j,(ch,start,last,syl)in enumerate(zip(text,initial,final,syllable)):
  if ch=='长'and text[j-1:j]=='道':start,last,syl='zh','ang','zhang'
  if ch=='处'and '丘处机'in text:start,last,syl='ch','u','chu'
  if ch in '！？，。…、':
   t=.41 if j==len(text)-1 else .64 if ch in '，、' else .885
   track.append([j,ch,t,[],None]);continue
  tail=(j==len(text)-1 or text[j+1]in '。！？…，、')
  strong=1. if tail else .886+.108*math.sin(j*2.811+item['enter']*.29)
  width=1. if last in ['i','v','ie','ian','in','ing','ei']else .42 if 'i'in last else .2
  wide=.44 if last in ('ai','a','ia','iang','ang')else width
  if 'a'in last:opening=.902
  elif last in ('ou','uo','o','iao','ao'):opening=.676
  elif 'e'in last:opening=.58
  elif last in ('u','un','v','ui','i'):opening=.307
  else:opening=.463
  roundness=1 if last in ('o','u','un','uo','v','ou','ong','iong','iu')else .33 if 'u'in last else .08
  if start in ('b','m','p'):attack=[0,0,.053]
  elif start=='f':attack=[.108,.046,.255]
  elif start in ('zh','ch','sh','z','c','s','j','q','x'):attack=[.152,.27 if start in ('zh','ch','sh')else .04,.51]
  elif start=='w'or last.startswith('u'):attack=[.217,.85,.024]
  else:attack=[.21,.18*roundness,.259]
  if last.endswith('o') or last in ('ou','iu','u'):release=[.278,.945,.068]
  elif last.endswith('i'):release=[.262,.078,.84]
  elif last.endswith('n')or last.endswith('g'):release=[.217,.293*roundness,.31]
  else:release=[.266,.168,.242]
  sustain=[opening*strong,roundness,.87*wide]
  dur=(1.13 if tail else 1.)*(1+.083*math.cos(.95*j+item['enter']*.17))
  if ch in '的了个着呢得吗吧子':dur*=.765;sustain[0]*=.867
  track.append([j,ch,dur,[attack,sustain,release],syl])
 dur=item['exit']-item['enter'];unit=dur/sum(r[2]for r in track)
 at=0;keys=[];phonemes=[]
 for j,ch,weight,form,syl in track:
  d=weight*unit
  if form:
   keys.extend([(at+.057*d,form[0]),(at+.43*d,form[1]),(at+.885*d,form[2])])
  else:keys.append((at+.566*d,[.015,.04,.025]))
  phonemes.append([ch,syl,round(at,3),round(at+d,3)])
  at+=d
 assert abs(at-dur)<.001
 keys.insert(0,(-.425,[0,0,0]));keys.append((dur+.124,[0,0,0]))
 result=[]
 for j in range(3):
  y=np.interp(np.arange(dur)+.415,[k[0]for k in keys],[k[1][j]for k in keys])
  y=np.convolve(y,[.111,.778,.111]if j==0 else [.149,.702,.149],mode='same')
  result.append(y)
 return dict(cue=item['id'],sid=item['sid'],key=item['who'],enter=item['enter'],exit=item['exit'],ch=phonemes,shape=np.array(result).T.round(5).tolist())
if __name__=='__main__':
 items=get(V/'voices.json')
 a=[visemes(i)for i in items]
 print('场内试排',len(a),sum(len(x['ch'])for x in a),sum(len(x['shape'])for x in a))
 dump(V/'retake/diction.json',dict(hz=24,mode='对白窗口内排口形，未对实录',source=sha(V/'voices.json'),script=sha(Path(__file__)),items=a))
