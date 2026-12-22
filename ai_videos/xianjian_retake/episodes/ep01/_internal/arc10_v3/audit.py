from build import *
from concurrent.futures import ThreadPoolExecutor
import collections
def verify_img(f):
    with Image.open(f)as im:
        im.verify()
    if Path(f).stem in lookup or Path(f).parent.name=='arc_v3_assets':
        with Image.open(f) as im:
            assert im.width>490 and im.height>260
            arr=np.asarray(im)
            assert arr.std()>12
            return [f, sha(f), im.width, im.height,round(float(arr.std()),2)]
def media(n):
    data=read(board(n)/'audio_preview.json')
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',data['audio'],'-af','silencedetect=n=-58dB:d=4,volumedetect','-f','null','-'],stderr=subprocess.PIPE,check=True)
    log=r.stderr.decode(errors='replace')
    log=[s.split(']')[-1]for s in log.splitlines()if 'mean_volume:'in s or 'max_volume:'in s or 'silence_'in s]
    return n,log[:8]
out={};pics=set();refs=set();u=[]
for n in range(1,11):
    mf=board(n)/'audio_preview.json'
    a=read(mf)
    ev=read(w/f'ep{n:02}.json')
    assert ev['manifest']==sha(mf) and ev['sha']==sha(a['audio'])
    epframes=[]
    last=0
    for i in a['items']:
        assert abs(i['t']-last)<.002 and i['end']>i['t'],(n,i['title'])
        last=i['end']
        for f in i['frames']:
            assert i['t']-.002<=f['t']<i['end']
            pics.add(f['image']);epframes.append(f['image'])
        for q in i.get('referencePacks',[]):
            for r in q['images']:refs.add(r['path'])
    for c in a['chapters']:
        assert abs(next(i['t']for i in a['items'] if i['chapter']==c['id'])-c['t'])<.002
    for cue in a['cues']:
        assert 0<=cue['t']<cue['end']<=a['duration']+.01,(n,cue)
        assert '�' not in cue['text'],cue
    assert abs(a['duration']-last)<.002
    out[n]=dict(duration=last,chapters=len(a['chapters']),shots=len(a['items']),stills=len(epframes),captions=len(a['cues']),sha256=sha(mf))
    print(n,list(out[n].values())[:-1],flush=True)
with ThreadPoolExecutor(max_workers=5)as pool:
    checks=[i for i in pool.map(verify_img,sorted(pics|refs|set(f.as_posix() for f in (p/'arc_v3_assets').glob('*.png'))))if i]
    assert len(checks)==288 and len(set(i[1]for i in checks))==288,len(checks)
    soundscan=dict(pool.map(media,range(1,11)))
print(len(pics),len(refs),len(checks),sum(i['stills']for i in out.values()),sum(i['shots']for i in out.values()),flush=True)
print(soundscan,flush=True)
save(w/'audit.json',dict(manifests=out,distinctPictures=len(pics),distinctReferences=len(refs),newPictures=checks,sound=soundscan))
