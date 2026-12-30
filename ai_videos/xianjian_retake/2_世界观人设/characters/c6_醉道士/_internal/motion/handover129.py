"""本人物本次改版的隔离重开和交付检查。独立意见另存。"""
import sys,hashlib,traceback
from book import *
from state import NAMES,SKILLS,refresh,score,status_rev
from handoff import act
from checks import source,project,package
from edition import KEEP,SET7
def retained(rev,prior='v006'):
    j=project(rev);older=load(M/'takes'/prior/'source.json')
    assert digest(C/older['artifact'])==older['archiveSha']
    results={}
    for k in KEEP:
        a=M/'takes'/prior/k
        b=M/'takes'/(rev+'_clean')/k
        assert (b/'verify.ok').exists()
        metrics={}
        for item in ['pose.csv','contact.csv','swords.csv','screen.csv','probe.txt']:
            s=digest(a/item);r=digest(b/item)
            metrics[item]=dict(before=s,after=r,identical=s==r)
        assert (M/'checks'/prior/k/'source.json').is_file()
        oldcheck=load(M/'checks'/prior/k/'source.json')
        assert oldcheck['state']=='通过' and oldcheck['project']['archive']==older['archiveSha']
        results[k]=dict(files=metrics,identical=all(m['identical'] for m in metrics.values()),project=older['archiveSha'],check=digest(M/'checks'/prior/k/'source.json'),flag=digest(b/'verify.ok'))
        print(k,'相同' if results[k]['identical'] else [x for x,r in metrics.items() if not r['identical']],flush=True)
    textfile(M/'checks'/rev/'compare_unchanged.json',json.dumps(dict(before=prior,after=rev,project=j,entries=results),indent=2,ensure_ascii=False))
    return [k for k in results if not results[k]['identical']]
def test(rev,cues):
    failed=[]
    for k in cues:
        try:
            info=source(rev,k)
            print(k,'工程',info['state'],flush=True)
        except Exception:
            traceback.print_exc()
            failed.append(k)
    if rev=='v007':failed+=retained(rev)
    print('工程复验差异',failed,flush=True)
    assert not failed
def publish(rev,cues):
    failed=[]
    for k in cues:
        try:
            t=M/'takes'/rev/k
            assert (t/'export.ok').is_file()
            for f in ['color','white']:
                assert load(t/(f+'.played.json'))['ended']
            assert (outpath(rev,k)/'analysis.png').is_file()
            assert (M/'checks'/rev/k/'support.json').exists()
            if k in SKILLS:
                if k=='k6001':
                    import lesson_page
                    lesson_page.build(rev)
                else:
                    import skill_pages
                    skill_pages.build(k,rev)
            else:act(k,rev)
            res=package(rev,k)
            print(k,'归档',res['state'],res['notes'],res['links'],flush=True)
            if res['state']!='通过':failed.append(k)
        except Exception:
            traceback.print_exc()
            failed.append(k)
    print('需复核',failed,flush=True)
    refresh('约 3–5 小时','双片原速回看后逐项复审，继续核对真实光影下的剑路与交接。',False)
    assert not failed
if __name__=='__main__':
    task,rev=sys.argv[1:3]
    cues=sys.argv[3:] or (SET7 if task=='test' else [c for c in SET7 if c not in SKILLS])
    assert task in ('test','publish') and len(cues)==len(set(cues)) and all(c in NAMES for c in cues)
    (test if task=='test' else publish)(rev,cues)
