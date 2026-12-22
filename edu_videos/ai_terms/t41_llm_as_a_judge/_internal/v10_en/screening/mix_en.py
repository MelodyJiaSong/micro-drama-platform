from speaker import *
import numpy as np, soundfile as sf,subprocess
sys.path.insert(0,str(here.parents[5]/'tools'))
from edu_video import SR,trimmed

def assemble(rows):
    t=0
    tmp=here/'mix.tmp.m4a'
    with sf.SoundFile('voice.wav','w',SR,1,subtype='PCM_24') as out:
        for row in rows:
            lid=f"l{row['k']:02}"
            folder=here/'audio'/sys.argv[1]/lid
            wav=folder/(lid+'_s1.wav')
            rec=media_audio.LineRecords(folder).get(lid+'_s1.json')
            assert rec['text']==row['text'] and rec['sha256']==hashlib.sha256(wav.read_bytes()).hexdigest()
            x=trimmed(wav)
            n=len(x)/SR
            assert 0.9<len(row['text'].split())/n<5.2,(lid,n)
            start=out.tell()/SR
            out.write(np.zeros(round(.2*SR)))
            base=out.tell()/SR
            out.write(x)
            out.write(np.zeros(round(.54*SR)))
            first=row['cues'][0][0]
            env=np.mean(x[:len(x)//480*480].reshape(-1,480)**2,axis=1)
            pauses=np.convolve(env,np.ones(10)/10,'same')
            for cue in row['cues']:
                p=(cue[0]-first)*n/(row['speech_end']-first)
                if p:
                    r=np.arange(max(0,int(p*100)-43),min(len(env),int(p*100)+44))
                    p=r[np.argmin(np.minimum(pauses[r]*30000,3)+((r-p*100)/40)**2)]/100
                cue[0]=round(base+p,3)
            t=round(out.tell()/SR,3)
            row.update(start=round(start,3),speech_end=round(base+n,3),end=t)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i','voice.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp)],check=True)
    tmp.replace(here/'lecture.m4a')
    return t
