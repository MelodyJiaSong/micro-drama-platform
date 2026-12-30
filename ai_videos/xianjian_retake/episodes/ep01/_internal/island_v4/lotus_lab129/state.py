from pathlib import Path
import json
L=Path(__file__).resolve().parent
E=L.parents[2];P=E/'previews/ep03_lotus_photo127'
read=lambda p:json.loads(Path(p).read_bytes())
frames=read(P/'_internal/calibration.json')['shots']
def timeline():
 state=dict(bag='右胯',blade='左腰',hammer='右胯包内',fallen=[],seed='莲蓬里',charms='盒内',box='闭合',signal='四砖暗',bridge='水下',support='林道')
 transitions={24:dict(hammer='右手'),28:dict(hammer='右胯包内'),30:dict(seed='右掌'),31:dict(seed='右胯包内'),35:dict(hammer='右手'),36:dict(hammer='右胯包内'),37:dict(hammer='右手'),40:dict(hammer='右胯包内'),41:dict(hammer='右手'),56:dict(hammer='右手·有裂纹'),58:dict(box='打开'),59:dict(charms='左手五张'),60:dict(charms='右胯包内五张'),63:dict(hammer='双手·有裂纹'),64:dict(hammer='铁首铜箍木柄均碎'),67:dict(signal='仅西北砖闪白'),71:dict(signal='已踩实，白灭后金线亮'),72:dict(bridge='首柱升起'),73:dict(bridge='逐柱升齐')}
 collapse={27:1,35:2,38:3,46:4,55:5,65:6}
 result=[]
 for i,row in enumerate(frames,1):
  st={**state,**transitions.get(i,{})}
  if i in collapse:st['fallen']=[*state['fallen'],collapse[i]]
  contact=row['contacts'].get('少年',state['support'])
  if 41<=i<=44:contact='白玉台'
  if 46<=i<=48:contact='第四石台'
  if 53<=i<=57:contact='第五石台'
  st['support']=contact
  if i in (27,35,38,46,55,65):assert st['fallen']==list(range(1,collapse[i]+1))
  entry=dict(shot=row['shot'],camera=row['camera'],frames=row['range'],start=state,end=st,event=row['event'],eye=row['eye'],target=row['target'],lens=row['lens'])
  result.append(entry);state=st
 return result
if __name__=='__main__':
 (L/'continuity.json').write_text(json.dumps(timeline(),ensure_ascii=False,indent=1),'utf8')