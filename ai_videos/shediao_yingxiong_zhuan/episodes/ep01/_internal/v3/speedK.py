"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('qcspeed.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='884b2fb18d9dd025a70c0e20574c8bcfee36f4bfb03fcb739f19c7d2c7443e67'
_stage=_parent.read_text("utf8")
_stage=_stage.replace("path=V/p;receipt=V/'qc'/out","root=P/(p+('_review'if p=='board'else'_first'));path=root/'pair.mp4'\n endpoint='http://127.0.0.1:8766/episode-preview?path='+rel(root)\n receipt=V/'qc'/out\n n=get(root/'preview.json')\n assert path==R/n['pairedPreview']['path'] and sha(path)==n['pairedPreview']['sha256']")
_stage=_stage.replace('pg.goto(path.as_uri())',"pg.goto(endpoint,wait_until='domcontentloaded')")
_stage=_stage.replace("querySelector('video')","querySelector('.ep-player video')")
_stage=_stage.replace('readyState>=1','readyState>=2')
_stage=_stage.replace('setTimeout(r,91000)','setTimeout(r,860000)')
_stage=_stage.replace('v.playbackRate,events','v.playbackRate,width:v.videoWidth,height:v.videoHeight,events')
_stage=_stage.replace("  status['sha256']=sha(path);","  status['page']=endpoint;status['sha256']=sha(path);")
_stage=_stage.replace("if k not in ('events','measurement')","if k not in ('events','measurement','stalls','page','input','sha256')")
_stage=_stage.replace('==1\nif __name__',"==1 and status['width']==3840 and abs(status['elapsed_ms']/1000-status['duration'])<2\nif __name__")
exec(compile(_stage,str(_parent),"exec"))
