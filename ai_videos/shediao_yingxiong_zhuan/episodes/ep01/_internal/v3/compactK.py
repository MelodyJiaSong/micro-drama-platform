"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('compactM.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='20e0a569e05dc5ad4dad0edcff62746ac2c36f4b5487c260e3cd41193222ffe4'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from packM import *',"from packO import *\nfrom masterJ import cue,deliver_audio\nassert len(cue)==len(tl)==215\nassert deliver_audio()\ntl=cue\nstudio=E/'cue/_internal/v3/studio5/stamps.json'\nbyid={r['id']:r for r in get(studio)}\nassert len(byid)==len(sub)==207\ndef soundrow(r):\n z=byid[r['id']];q=next(x for x in cue if x['sid']==r['sid'])\n assert r['who']==z['who'] and r['speaker']==z['name'] and z['sid']==r['sid'] and z['text']in [c[1] for c in q['cues']]\n assert q['frame']-1.3<=z['inF']<z['outF']<=q['frame']+q['frames']+.5,(r['id'],z['inF']-q['frame'],z['outF']-q['frame']-q['frames'])\n return dict(r,words=z['text'],enter=max(float(q['frame']),z['inF']),exit=z['outF'])\ndetail['a19']='接上镜先入约0.05秒的对白。起画时已经开口。'\nsub=[soundrow(row) for row in sub]\ndetail['f20']='两只碗入镜，只翻靠镜头的那只，另一只不动。扣稳后指尖慢慢松开。'\ndetail['c13']='先稳住前臂，指腹轻搭腕上，确认后再抬眼。'\ndetail['e06']='两个人的位置与来路不变，柳下冷月，远处村灯，不在火场。'\ndetail['b05']='热汤放在身前的矮桌上，落稳才松开。'\n")
_stage=_stage.replace("root=V/'refM'/gid","root=V/'refK'/gid")
_stage=_stage.replace('inputsM.json','inputsK.json')
_stage=_stage.replace('filmingM.json','filmingK.json')
_stage=_stage.replace("edition='3M'","edition='第一集精剪'")
_stage=_stage.replace('else sun[pl])',"else'天亮后的客舍。晨光从窗棂落在素结和灰白布面上。' if k=='f07' else'夜深灯火将熄，窗纸照进蓝色月光。' if k=='f06' else sun[pl])")
_stage=_stage.replace('boardSid=k,selection=byref',"boardSid=k,sound=sha(studio),voices=[dict(id=z['id'],first=z['inF'],last=z['outF'],take=z['source']) for z in byid.values()if z['sid']==k],selection=byref")
exec(compile(_stage,str(_parent),"exec"))
