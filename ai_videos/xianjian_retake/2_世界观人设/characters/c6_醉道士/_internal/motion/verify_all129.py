"""只复核 c6 已封存的输入、原件、签字、双片和下载包，不发起制作。"""
from state import *
from reader129 import ledgers
from collections import Counter
import zipfile
from functools import lru_cache
from checks import refhash
SPAWNS=ROOT/'.audit/adhoc_agents/2026-12-29/c6-motion-129/spawns'
OBS=M/'checks/observed'
WORK=M/'checks/v009/reopen.json'
def md(p):return p.read_text(encoding='utf-8-sig')
def verify_original():
    assert ledgers()
    strips=load(OBS/'v05.json')
    clips={}
    for g,s in strips.items():
        for r in s['selected']:
            values=clips.setdefault(s['clip'],{})
            n=r['frame']
            assert values.setdefault(n,(r['ms'],r['pixels']))==(r['ms'],r['pixels'])
    assert len(clips)==14
    allpoints=0;alt=0
    for key,data in clips.items():
        f=OBS/(('v05match_' if key=='altar'else 'v04match_'if key=='first'else 'match129_')+key+'.json')
        obj=load(f)
        assert {s['base'] for s in obj['samples']}==set(data)
        for row in obj['samples']:
            assert data[row['base']]==(row['baseMs'],row['basePixels'])
            allpoints+=1
            if row['match']:
                assert row['different']==0
            else:
                alt+=1
                match=load(OBS/('samekeys_'+key+'.json'))
                same=next(e for e in match['samples']if e['base']==row['base'])
                assert same['match'] and not same['different'] and same['basePixels']==row['basePixels']
        for mode in ['baseline','repeat']:
            d=HOME_R/mode/key
            assert load(d/'video.json')['sha256']==digest(d/'play.mp4') and (d/'receipt.json').is_file()
    assert (allpoints,alt)==(299,6)
    base=M/'reviews/base129/report.md'
    assert digest(base)==digest(SPAWNS/'base129/output.md')=='4def2cc1e33171338b2da50fce7d4d57edc6688f417f1b49adc6759384208058'
    return dict(strips=len(strips),clocks=allpoints,images=329,corroborated=alt,receipts=sum((p.parent/'receipt.json').is_file() for p in HOME_R.glob('*/*/video.json')),actor=digest(base))
@lru_cache(maxsize=None)
def project_record(v):
    src=load(M/'takes'/v/'source.json')
    package=C/src['artifact']
    assert digest(package)==src['archiveSha']
    if v!='v005':assert digest(M/'takes'/v/'download.zip')==src['archiveSha']
    assert refhash(src['hashes'])==src['sourceFingerprint']
    with zipfile.ZipFile(package)as z:
        assert z.testzip() is None and len(z.namelist())==len(src['hashes'])
        for name,sha in src['hashes'].items():
            assert hashlib.sha256(z.read('C6Motion/'+name.replace(chr(92),'/'))).hexdigest()==sha
            if v=='v009':assert digest(C/'C6Motion'/name)==sha,name
    return src
def project_detail():
    state=load(WORK)
    assert state['state']=='通过' and state['frames']==6252 and len(state['entries'])==21
    assert state['archive']==project_record('v009')['archiveSha']==digest(M/'takes/v009/download.zip')
    assert state['baseline']==digest(M/'checks/v008/edit_reopen.json')
    assert set(state['changed'])=={'README.md','Assets/Editor/Export.cs'}
    assert state['editor'][0]=='6000.7.1f1'
    assert set(state['entries'])==set(NAMES)
    for k,e in state['entries'].items():
        for name,sha in e['compared'].items():
            assert sha==digest(M/'takes/v008_clean'/k/name)==digest(M/'takes/v009_clean'/k/name),(k,name)
        assert e['passed']==digest(M/'takes/v009_clean'/k/'verify.ok')
    for cue,frame in [('k6002',520),('k6003',250),('a612',87)]:
        assert state['entries'][cue]['preview']==dict(frame=frame,loop=True,playing=cue!='a612',rate=.25)
    return dict(work=state['archive'],editor=state['editor'][0],source=state['inputs'],reopen=digest(WORK),frames=state['frames'],tracks=len(state['entries']))
def checked_report(r):
    f=M/r['report'];peer=SPAWNS/f.parent.relative_to(M/'reviews')/'output.md'
    assert digest(f)==digest(peer)==r['signature'],f
    return md(f)
def hash_reference(record):
    return refhash({k:v for k,v in record.items() if k not in ('reference','state','revision','cue','recorded','checker')})
def item(k):
    v=status_rev(k); source=project_record(v)
    c=M/'checks'/v/k
    src,pack,r=(load(c/(t+'.json'))for t in ['source','pack','review'])
    assert all(a['state']=='通过'and a['revision']==v and a['cue']==k for a in [src,pack,r])
    assert r['archive']==pack['archive']==src['project']['archive']==source['archiveSha']
    assert r['sourceFingerprint']==pack['inputs']==src['project']['inputs']==source['sourceFingerprint']
    assert hash_reference(src)==src['reference'] and hash_reference(pack)==pack['reference'],k
    for key in (['art','original']if k in SKILLS else ['original']):
        a=load(c/(key+'.json'))
        assert a['cue']==k and a['state']=='通过' and a['signature']==r['signature'] and a['archive']==r['archive'] and a['report']==r['report']
    assert pack['page']==digest(head(k)) and not pack['notes']
    signed=checked_report(r)
    assert pack['page'] in signed,(k,'原签页已变')
    if k in SKILLS:
        reviewer=(M/r['report']).parent.relative_to(M/'reviews')
        archive=M/'history'/v/k/('_'.join(reviewer.parts))
        assert digest(archive/head(k).name)==pack['page']==load(archive/'pack.json')['page']
    if k in ('a612','a618'):
        prior=M/'reviews/r03/retake/report.md'
        assert digest(prior)==digest(SPAWNS/'r03/retake/output.md')
        signed+='\n'+md(prior)
    assert all(d in signed for d in [pack['archive'],*pack['movies'].values()]),(k,'包或原片未绑定')
    doc=score(k,v)
    assert all(doc[a]=='通过'for a in ['source','pack','review','original'])
    assert k not in SKILLS or doc['art']=='通过'
    assert all(doc[j] for j in ['angles','color','white','pair','played','evidence'])
    t=M/'takes'/v/k; out=outpath(v,k)
    for nm,sha in src['paths'].items():
        assert digest(t/nm)==digest(M/'takes'/(v+'_clean')/k/nm)==sha
    assert pack['sourceAlignment']==src['paths']['pose.csv']==digest(t/'color.csv')==digest(t/'white.csv')
    assert pack['decoded']==digest(t/'quality.json') and set(pack['movies'])=={'color.mp4','white.mp4'}
    metadata=load(t/'quality.json')
    assert metadata['frames']==pack['frames']==load(WORK)['entries'][k]['frames']
    for nm,sha in pack['movies'].items():
        tr=metadata['tracks'][Path(nm).stem]
        assert digest(t/nm)==digest(out/nm)==tr['sha256']==sha
        assert tr['decoded']==pack['frames']and not tr['black']
    for nm,sha in pack['stills'].items():assert digest(out/(nm+'.png'))==sha
    for nm,sha in pack['film'].items():assert digest(dest(k)/nm)==sha
    assert pack['proof']=={p.name:digest(p)for p in proofs(k)}
    return dict(cue=k,revision=v,frames=pack['frames'],page=pack['page'],archive=r['archive'],sourceFingerprint=pack['inputs'],source=digest(c/'source.json'),
                package=digest(c/'pack.json'),review=digest(c/'review.json'),report=r['report'],signature=r['signature'],
                original=digest(c/'original.json'),art=digest(c/'art.json') if k in SKILLS else None,clips=pack['movies'],
                freezes=len(pack['proof']),links=pack['links'],held=pack.get('holdReviews',[]),dropped=sum(d['dropped'] for d in pack['playback'].values()))
def test():
    certificate=verify_original()
    print('原作与人物',certificate,flush=True)
    details=project_detail()
    print('可编辑包',details,flush=True)
    docs={}
    for k in NAMES:
        docs[k]=item(k)
        print(k,docs[k]['revision'],docs[k]['frames'],docs[k]['report'],flush=True)
    frames=sum(j['frames']for j in docs.values())
    assert frames==6252 and len(docs)==21
    assert Counter(p['revision'] for p in docs.values())==dict(v006=6,v007=12,v008=3)
    print('封存核对完成',frames,'浏览器掉帧计数',sum(j['dropped'] for j in docs.values()),flush=True)
    return dict(baseline=certificate,desktop=details,records=docs,checker=digest(Path(__file__)))
if __name__=='__main__':
    if '--items' in sys.argv:
        import traceback
        for k in NAMES:
            try:print(k,item(k)['frames'],flush=True)
            except Exception:traceback.print_exc()
    else:
        allresults=test()
        textfile(OBS/'archive129.json',json.dumps(allresults,ensure_ascii=False,indent=2))
