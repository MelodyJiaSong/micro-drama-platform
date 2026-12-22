from speak import here
from tools.media_audio import LineRecords,RequestLog,MediaClient,audio_request_id
from tools.media_client import HttpClient
import json,hashlib,subprocess
p=here/'audio/l60'
spec=json.loads((p/'gen.json').read_text('utf8'))
r='4cf5bbee-acb0-5f67-8861-698c32bc7c6e'
text=spec['items'][0]['text']
assert audio_request_id('seed_audio',text,1,spec['voice'])==r
q=dict(submit_id=r,name=r+'-0.mp3')
client=MediaClient()
wav=p/'l60_s1.wav'
def retrieve():
    with HttpClient(timeout=120,trust_env=False) as c:
        from urllib.parse import urlencode
        res=c.get(client.url+'/api/tools/artifact?'+urlencode(q),headers=client.headers)
        res.raise_for_status()
    src=p/q['name']
    src.write_bytes(res.content)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(src),'-ar','48000','-ac','1','-c:a','pcm_s24le',str(wav)],check=True)
    return dict(source=src.name,sha256=hashlib.sha256(res.content).hexdigest(),output_sha=hashlib.sha256(wav.read_bytes()).hexdigest())
info=RequestLog(p).invoke('media_generation_service','GET /api/tools/artifact',dict(**q,output=str(wav),recovery='原提交号查询返回 status 50 和音频条目；仅补收原提交'),retrieve)
LineRecords(p).put('l60_s1.json',dict(model='seed_audio',text=text,options=spec['voice'],voice_id=spec['voice']['voice_id'],attempt=1,audio=wav.name,request_id=r,job_id=r,sha256=info['output_sha'],recovery=info))
print(info)
