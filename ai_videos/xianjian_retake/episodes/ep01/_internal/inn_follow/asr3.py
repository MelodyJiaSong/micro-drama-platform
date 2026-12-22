from sluice_ready import out,work as orig,review
import screen
screen.work=out
import editing
editing.work=out
editing.stage=out/'edit'
editing.stage.mkdir(exist_ok=True)
editing.release=editing.ep/'previews/s1_abyss_cut'
editing.package=editing.release/'_internal'
import align
align.story=editing.read(review)
from align import *
import qc_edit
import traceback
def voicecheck(k,f):
 dest=work/'transcripts'
 dest.mkdir(exist_ok=True)
 src=dest/(k+'.mp3')
 req=dest/(k+'.start.json')
 result=dest/(k+'.json')
 if not req.exists()and not result.exists():
  ffcmd('-y','-i',f,'-vn','-ar','16000','-ac',1,'-b:a','56k',src)
  args=['transcribe','--audio',str(src),'--out',str(result),'--authorization','用户授权第二场重拍和EP01剩余场次出片剪辑、复核，远程核对对白、字幕和时间。']
  with req.open('x',encoding='utf8')as fp:json.dump(dict(original=rel(f),video=sha(f),audio=sha(src),stamp=stamp()),fp)
  invoke('creation transcribe',dict(argv=args,original=rel(f),source=RequestLog.file(src),target=rel(result)),lambda:MediaClient().provider_cli('creation',args))
 if result.exists():
  p=read(result)
  assert p['http_status']==200 and p['source_sha256']==sha(src)and read(req)['video']==sha(f)
  return p['actual_transcription']

from innbase import d
work=d

