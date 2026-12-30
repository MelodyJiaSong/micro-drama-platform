from speaker import *
from tools.service_request import RequestLog
from tools.media_client import MediaClient
import subprocess
def fetch(m):
 spec=json.loads(m.read_text('utf8'));item=spec['items'][0];opt=spec['voice'];text=item['text']
 lid=item['id'];p=m.parent;wav=p/(lid+'_s1.wav')
 if wav.exists():return
 model=spec['generation']['model'];r=media_audio.audio_request_id(model,text,1,opt)
 client=MediaClient()
 job=RequestLog(p).invoke('media_generation_service','GET /v1/jobs',dict(job_id=r),lambda:client.request('GET','/v1/jobs/'+r))
 print(p.parent.name,lid,job['state'],str(job.get('error'))[:200],str(job.get('result',{}))[:240],flush=True)
 if job['state']=='completed':
  files=RequestLog(p).invoke('media_generation_service','GET artifacts',dict(job_id=r,output=str(p)),lambda:client.download(r,p))
  src=next(Path(x) for x in files if Path(x).suffix.lower() in ['.mp3','.wav','.m4a'])
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-ar','48000','-ac','1','-c:a','pcm_s24le',str(wav)],check=True)
  media_audio.LineRecords(p).put(lid+'_s1.json',dict(request_id=r,job_id=r,text=text,model=model,voice_id=opt['voice_id'],options=opt,sha256=hashlib.sha256(wav.read_bytes()).hexdigest(),audio=wav.name,attempt=1))
if __name__=='__main__':
 for m in (here/'audio').glob('*/*/gen.json'):fetch(m)
