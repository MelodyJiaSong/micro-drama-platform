"""Storyboard edit in whole 24 fps exposures. Keep every selected source take in its own shot."""
from common import *
from copy import deepcopy
ARC=E/'previews/ep05_arc_v7'
ARC7=get(ARC/'audio_preview.json')
SPEECH=get(E/'_internal/arc10_v4/mix5.json')
FOCUS=E/'previews/ep05_temple_lesson_30'
HERO="ep05_s6_st5"
IDX=KEYS.index(HERO)
PARTIAL=Z/'assets'
MOVES={3:4,4:4,12:8,13:30,17:10}
VIEWS=V/'_internal'
OFF=26.25
FPS=24
def edit():
 items=[]
 for i,(it,old) in enumerate(zip(PREV['items'],ARC7['items'])):
  assert old['shot']==it['shot']
  a=round((old['t']+(OFF if i>IDX else 0))*FPS)
  b=round((old['end']+(OFF if i>=IDX else 0))*FPS)
  d={'key':KEYS[i],'index':i+1,'first':a,'limit':b,'frames':b-a,'t':a/FPS,'end':b/FPS,'generate':MOVES.get(i,PREV['seedance']['groups'][i]['seconds'])}
  assert b-a<=FPS*d['generate']
  if items:assert a==items[-1]['limit']
  d['dialogue']=[]
  for cue in ARC7['cues']:
   if not old['t']<=cue['t']<old['end']:continue
   take=SPEECH['takes'][cue['voice']]
   # Give the camera twelve frames to leave the eaves before the teacher begins the line.
   start=round((cue['t']-old['t'])*1000) if i!=IDX else 512
   d['dialogue'].append(dict(track=cue['voice'],actor=cue['who'],words=cue['text'].split('　',1)[-1],startMs=start,endMs=start+round(take['seconds']*1000),voiceOver=cue['voice'] in ('059_3','059_4')))
  items.append(d)
 assert [items[IDX]['frames'],items[-1]['limit']]==[720,3030]
 return items
CUT=edit()
MASTER=CUT[IDX]['t']
END=CUT[-1]['end']
if __name__=='__main__':put(Z/'exposures.json',CUT);print(MASTER,END)
