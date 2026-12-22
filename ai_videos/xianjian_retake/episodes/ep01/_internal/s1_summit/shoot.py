from common_s import *
from tools.gen_turntable_videos import video_url
from concurrent.futures import ThreadPoolExecutor,as_completed
scope=read(work/'scope.json')
def ledger(k):return work/'ledger'/(k+'.json')
def guard(k):
    p=pack(k)
    item=scope['packs'][k]
    assert sha(p/'manifest.json')==item['manifest']
    man=read(p/'manifest.json')
    assert [sha(p/r['upload']) for r in man['refs']]==item['uploads']
    assert not any(read(f)['prompt_sha256']==item['prompt'] for f in (p.parent/'renders').glob('*/generation.json'))
    assert not any(read(f)['manifest']['prompt_sha256']==item['prompt'] for f in (p.parent/'renders/.pending').glob('*.json'))
    if k not in groups:assert k in read(work/'pickup.json')
    return item
def submit(k):
    p=ledger(k)
    if p.exists():return read(p)
    item=guard(k)
    row=dict(key=k,status='submitting',time=stamp(),prompt=item['prompt'],attempt=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(work)+'/'+k+'/'+item['prompt'])))
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as fp:json.dump(row,fp)
    print(stamp(),k,'submitting',flush=True)
    try:
        res=shot_take.submit(ep,k,stage='final',no_draft='用户明确要求本场重拍出正片，沿用已确认的 Seedance 720p 和声音。'+auth)
        if not res:raise RuntimeError('无受理回执，需检查原日志')
        sid,credit,sent,meta=res
        assert sid and sid!='None' and meta['resolution']=='720p' and sent[1]['prompt_sha256']==item['prompt']
        row.update(status='pending',sid=sid,credits=credit,accepted=stamp())
    except BaseException as err:
        row.update(status='check',error=str(err)[:225],last=stamp())
        print(k,'check',str(err)[:155],flush=True)
    save(p,row)
    return row
def collect(row):
    k=row['key'];p=ledger(k)
    if row['status']!='pending':return
    sid=row['sid']
    receipt=read(shot_take.pending_file(ep,k,sid,'final'))
    assert receipt['manifest']['prompt_sha256']==row['prompt']
    for ix in range(85):
        state=shot_take.query(ep,sid,None)
        remote=state.get('gen_status','?')
        row.update(checked=stamp(),remote=remote)
        save(p,row)
        if remote=='success' and video_url(state):
            cache=work/'staging'/k;cache.mkdir(parents=True,exist_ok=True)
            f=cache/(k+'_'+sid[:8]+'.mp4')
            for j in range(3):
                try:
                    if not f.exists() or shot_take.media_problem(f,scope['packs'][k]['duration']):
                        part=cache/('get'+str(j)+'.mp4')
                        RequestLog(ep).download('dreamina',video_url(state),part,timeout=300,attempt=j+1)
                        err=shot_take.media_problem(part,scope['packs'][k]['duration'])
                        if err:raise ValueError(err)
                        part.replace(f)
                    break
                except Exception:
                    if j==2:raise
            streams=probe(f)['streams']
            assert any(s.get('width')==1280 and s.get('height')==720 for s in streams) and any(s['codec_name']=='aac' for s in streams)
            exists=[t.parent for t in (pack(k).parent/'renders').glob('*/generation.json') if read(t)['submit_id']==sid]
            folder=exists[0] if exists else shot_take.make_take(ep,k,sid,f,row['credits'],'seedance2.5',(receipt['prompt'],receipt['manifest']),meta=receipt['meta'])
            movie=folder/read(folder/'generation.json')['video']
            assert sha(movie)==sha(f)
            row.update(status='stored',path=rel(movie),streams=streams,sha=sha(f),saved=stamp())
            save(p,row);print(stamp(),k,'stored',flush=True)
            return
        if remote in ['fail','failed','cancelled']:
            row.update(status='failed',reason=str(state.get('fail_reason',''))[:300])
            save(p,row);print(stamp(),k,remote,row['reason'],flush=True);return
        if ix%4==0:print(stamp(),k,remote,flush=True)
        time.sleep(22)
def main(keys):
    assert (work/'ready.json').exists() and not shot_take.filming_checks(ep,keys)
    with ThreadPoolExecutor(max_workers=4) as start,ThreadPoolExecutor(max_workers=6) as wait:
        futures=[start.submit(submit,k) for k in keys]
        pending=[]
        for fut in as_completed(futures):
            item=fut.result()
            if item['status']=='pending':pending.append(wait.submit(collect,item))
        for f in as_completed(pending):f.result()
if __name__=='__main__':main(sys.argv[1:] or groups)

