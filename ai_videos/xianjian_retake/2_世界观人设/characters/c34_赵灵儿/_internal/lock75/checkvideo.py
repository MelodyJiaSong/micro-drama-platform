from common34 import *
role=li.name
def audition_sound():
 ff('-i',video,'-map','0:a:0','-vn','-c:a','libmp3lame','-b:a','192k',work/(role+'_ZL75.mp3'))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
def views():
 data=probe(video)
 print([(r['codec_type'],r.get('width'),r.get('height'),r['duration'],r.get('r_frame_rate'))for r in data])
 ff('-xerror','-i',video,'-f','null','-')
 ff('-i',video,'-vf',"select='not(mod(n,6))',scale=141:250,tile=7x6:padding=1:margin=2",'-frames:v','1','-q:v','2',work/'rotation.jpg')
def asr():
 path=work/(role+'_ZL75.mp3')
 if not path.exists():audition_sound()
 target=work/'transcript.json'
 if not target.exists() and not (work/'asr.json').exists():
  client,log=MediaClient(),RequestLog(target)
  argv=['transcribe','--audio',str(path),'--out',str(target),'--authorization','用户要求重出 ZL75 人物试镜，核对本条中文对白，无本地模型。']
  save(work/'asr.json',dict(input=sha(path),start=ts()))
  log.invoke('media_generation_service','creation transcribe',{'argv':argv},lambda:client.provider_cli('creation',argv))
 if target.exists():
  transcript=read(target)
  print('asr',transcript.get('http_status'),transcript.get('source_sha256')==sha(path),str(transcript.get('actual_transcription',{}).get('text',''))[:150])
 else:print('no transcript')
if __name__=='__main__':
 views();asr()

