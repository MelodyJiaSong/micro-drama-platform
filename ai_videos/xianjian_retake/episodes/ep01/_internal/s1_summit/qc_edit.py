from editing import *
def check(f):
    ed=read(stage/'edl.json')
    meta=probe(f)['streams']
    v,a=meta[:2]
    d=ed['duration']; assert v['width']==1280 and v['height']==720 and v['avg_frame_rate']=='24/1'
    assert set(u['codec_name'] for u in meta)==set(['h264','aac','mov_text'])
    assert abs(float(v['duration'])-d)<.0005 and abs(float(a['duration'])-d)<.025 and int(v['nb_frames'])==frames(d)
    h=sha(f)
    for k,src in ed['sources'].items():
        if k.startswith('ai_videos/'):
            assert k==src['file'] and sha(root/k)==src['sha256'] and (root/k).with_name('generation.json').exists()
            continue
        take=read(work/'ledger'/('ep1_s1_'+k+'.json'))
        assert take['status']=='stored' and take['sha']==src['sha256']==sha(root/src['file'])
    assert ed['edits'][0]['start']==0 and all(x['end']==y['start'] for x,y in zip(ed['edits'],ed['edits'][1:])) and ed['edits'][-1]['end']==frames(d)
    assert len({x['shot'] for x in ed['marks']})==len(ed['marks']) and all(a['t']<b['t']for a,b in zip(ed['marks'],ed['marks'][1:])) and ed['marks'][0]['t']==0 and ed['marks'][-1]['t']<d
    p=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-xerror','-threads','5','-i',str(f),'-map','0:v:0','-map','0:a:0','-vf','blackdetect=d=0.18:pix_th=0.06,freezedetect=n=-50dB:d=0.42','-af','silencedetect=noise=-62dB:d=0.22,ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
    log=p.stderr.decode('utf8','replace')
    (stage/'qc.log').write_text(log,encoding='utf8')
    black=re.findall(r'black_start:.*',log)
    freeze=re.findall(r'freeze_start:.*',log)
    quiet=re.findall(r'silence_start:.*',log)
    levels=log.rsplit('Summary:',1)[-1]
    il,tp=float(re.search(r'I:\s*(-?[\d.]+) LUFS',levels)[1]),float(re.search(r'Peak:\s*(-?[\d.]+) dBFS',levels)[1])
    receipt=dict(sha=h,streams=meta,black=black,freeze=freeze,silence=quiet,lufs=il,peak=tp,shots=len(ed['marks']),cut_count=len(ed['edits']),sources_ok=True,frames_ok=True,at=stamp())
    print(black,freeze,quiet,il,tp)
    save(stage/'qc.json',receipt)
    assert not black and not freeze and not quiet and -20<il<-14 and tp<=-1
if __name__=='__main__':check(stage/'s1_summit_cut.mp4')

