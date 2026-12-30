"""Inspect timestamps, luma changes and neutrality on all decoded frames."""
from geo import HERE,ROOT,OUT
import subprocess as sp, cv2, hashlib,json,numpy as np
from fractions import Fraction
def check(p):
    data=json.loads((p/'preview.json').read_text(encoding='utf8'))
    f=ROOT/data['video']
    key=hashlib.sha256(f.read_bytes()).hexdigest()
    assert key==data['sha256'] and key[:12]==data['editVersion']
    assert data['items'][0]['t']==0 and data['items'][-1]['end']==43
    assert all(a['end']==b['t'] for a,b in zip(data['items'],data['items'][1:]))
    assert all((ROOT/item['image']).is_file() and item['chapter'] in {c['id'] for c in data['chapters']} for item in data['items'])
    r=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,r_frame_rate,time_base,duration,pix_fmt:packet=pts,duration','-of','json',str(f)]))
    stream,=r['streams']
    pts=sorted([int(packet['pts']) for packet in r['packets']])
    dt=Fraction(stream['time_base'])*60
    assert len(pts)==2580 and all(t*dt==n for n,t in enumerate(pts)) and all(int(q['duration'])*dt==1 for q in r['packets'])
    assert stream['pix_fmt']=='yuv420p' and float(stream['duration'])==43.
    ww=stream['width'];hh=stream['height'];size=ww*hh
    prev=None;diffs=[];chroma=[255,0]
    with sp.Popen(['ffmpeg','-nostdin','-v','error','-i',str(f),'-vf','format=yuv420p','-f','rawvideo','-'],stdout=sp.PIPE) as v:
        for n in range(2580):
            img=np.frombuffer(v.stdout.read(size*3//2),np.uint8)
            assert len(img)==size*3//2
            y,uv=img[:size].reshape(hh,ww),img[size:]
            chroma[0]=min(chroma[0],int(np.min(uv)))
            chroma[1]=max(chroma[1],int(np.max(uv)))
            if prev is not None:
                diffs.append(cv2.mean(cv2.absdiff(y,prev))[0])
            prev=y
        assert not v.stdout.read()
        assert v.wait()==0
    assert chroma==[128,128]
    result=dict(file=f.name,sha256=key,pts='n / 60',frames=len(pts),seconds=43,chapters=len(data['chapters']),segments=len(data['items']),uvRange=chroma,adjacentDuplicates=diffs.count(0),maxDelta=round(max(diffs),3),maxDeltaAt=round((np.argmax(diffs)+1)/60,3))
    print(result,flush=True)
    assert not result['adjacentDuplicates']
    return result
if __name__=='__main__':
    folder=HERE.parent
    checks=[check(p) for p in (folder,folder.with_name(folder.name+'_top'))]
    (OUT/'check_media.json').write_text(json.dumps(checks,indent=2))
