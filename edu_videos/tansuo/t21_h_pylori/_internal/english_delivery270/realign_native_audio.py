import hashlib
import json
import subprocess
import wave
from pathlib import Path
import numpy as np
from scipy.signal import correlate

TOPIC=Path(__file__).resolve().parents[2]
WORK=TOPIC/'_internal/english_delivery270'
timeline=json.loads((TOPIC/'_internal/revision259/production_timeline.en.json').read_text(encoding='utf-8'))
folder=TOPIC/'renders/english270/native_pcm'
folder.mkdir(parents=True,exist_ok=True)
ledger=[]
joined=folder/'joined.wav'
with wave.open(str(joined),'wb') as output:
    output.setnchannels(1);output.setsampwidth(2);output.setframerate(48000)
    for shot in timeline['shots']:
        part=shot['segments'][0]
        source=TOPIC/part['video']
        assert hashlib.sha256(source.read_bytes()).hexdigest()==part['sha256']
        frames=round(float(shot['duration'])*48000)
        if shot['id']=='V27':
            pcm=b'\0'*(frames*2)
        else:
            pcm=subprocess.run(['ffmpeg','-v','error','-i',str(source),'-vn','-ac','1','-ar','48000','-af',f"apad,atrim=0:{shot['duration']}",'-f','s16le','-'],capture_output=True,check=True).stdout
            pcm=(pcm+b'\0'*(frames*2))[:frames*2]
        output.writeframesraw(pcm)
        ledger.append({'shot':shot['id'],'source':part['video'],'sha256':part['sha256'],'offset_samples':round(float(shot['offset'])*48000),'frames':frames})
with wave.open(str(joined),'rb') as stream:total=stream.getnframes()
assert total==round(timeline['duration']*48000)

def decode(path,ss,t):
    result=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',str(path),'-t',str(t),'-vn','-ac','1','-ar','8000','-f','f32le','-'],capture_output=True,check=True)
    return np.frombuffer(result.stdout,dtype='<f4').astype('float64')
def locate(source,reference,search_start,search_duration,source_duration):
    a=decode(source,0,source_duration);b=decode(reference,search_start,search_duration)
    corr=correlate(b,a,mode='valid',method='fft');energy=np.r_[0,np.cumsum(b*b)];windows=energy[len(a):]-energy[:-len(a)]
    normalized=corr/np.sqrt(np.maximum(windows*np.dot(a,a),1e-20));i=int(np.argmax(normalized))
    return {'audio_start':search_start+i/8000,'correlation':float(normalized[i])}
source=TOPIC/'renders/production720p/V26/en/segment_01/video.mp4'
old=locate(source,TOPIC/timeline['final'],359,22,8)
new=locate(source,joined,359,22,8)
assert new['correlation']>.99 and abs(new['audio_start']-361.664)<.002
result={'voice_master':joined.relative_to(TOPIC).as_posix(),'sha256':hashlib.sha256(joined.read_bytes()).hexdigest(),'format':'PCM s16le, mono, 48000Hz','total_frames':total,'duration':total/48000,'policy':'原生表演不重配；逐镜PCM按实际剪辑偏移拼接，V27保持静音，避免旧AAC拼接后重建时钟的累计偏移。',
    'v26_expected_offset':361.664,'old_final_v26_waveform':old,'new_pcm_v26_waveform':new,'old_final_offset_error_seconds':old['audio_start']-361.664,'source_ledger':ledger,'limits':'波形与样本计数机检，不证明读音或音色自然。'}
(WORK/'native_audio_realignment.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='source_ledger'},ensure_ascii=False))
