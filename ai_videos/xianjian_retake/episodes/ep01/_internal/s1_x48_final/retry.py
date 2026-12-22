from shoot import *
def receipts(k):
    out={}
    with (ep/'_internal/request_log.md').open(encoding='utf8') as f:
        for line in f:
            if '"stdout"' not in line or k not in line:continue
            try:r=json.loads(json.loads('{'+line.strip().rstrip(',')+'}')['stdout'])
            except Exception:continue
            if r.get('submit_id') and r.get('prompt','').strip()==(pack(k)/'prompt.txt').read_text('utf8').strip():out[r['submit_id']]=r
    return list(out.values())
def rejected(r):
    return r.get('gen_status')=='fail' and not r.get('credit_count') and not r.get('result_json') and 'upload audio' in r.get('fail_reason','') and 'duration 0.000' in r['fail_reason']
def try_once(k):
    original=read(ledger(k))
    assert original['status']=='check' and not original.get('sid')
    guard(k)
    rows=receipts(k)
    print(k,'receipts',[(r.get('submit_id'),r.get('gen_status'),r.get('credit_count')) for r in rows])
    assert rows and all(rejected(r) for r in rows)
    last=rows[-1]
    q=shot_take.query(ep,last['submit_id'],None)
    assert rejected(q) and q['submit_id']==last['submit_id']
    evidence=work/'refused'/(k+'_'+last['submit_id']+'.json')
    assert not evidence.exists()
    checks={}
    for ref in read(pack(k)/'manifest.json')['refs']:
        if ref['kind']=='audio':
            src=pack(k)/ref['upload']
            assert sha(src)==ref['sha256']
            length=float(probe(src)['streams'][0]['duration'])
            assert 2<=length<=30
            checks[ref['key']]=length
    assert checks
    attempt=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(work)+'/'+k+'/upload-after/'+last['submit_id']))
    save(evidence,dict(first=original,verified=q,lengths=checks,nextAttempt=attempt,explanation='确认供应商上载音频时长误报为零，返回失败，无视频、无扣点回执。复核原件指纹及真实时长后重试。'))
    ledger(k).replace(evidence.with_suffix('.prior.json'))
    os.environ['MEDIA_GENERATION_ATTEMPT']=attempt
    row=submit(k)
    if row.get('sid'):collect(row)
if __name__=='__main__':
    for k in sys.argv[1:]:
        for a in range(3):
            if read(ledger(k))['status']!='check':break
            try_once(k)

