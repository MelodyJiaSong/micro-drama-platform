"""EP3 133 放映回归。保留 132 的原始资料，单独核对本批唯一获准的片段。

只读本机文件。不能创建清单、批准参考或提交请求。完整混剪的旧空间记录
仍由 preview_handoff 原样报告，历史核对不替代新出片的检查。
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

L = Path(__file__).resolve().parent
EP = L.parents[2]
ROOT = EP.parents[3]
sys.path.insert(0, str(ROOT))
from tools.preview_handoff import check, digest
from tools.visual_usage import VisualUsage

def read(f):
    return json.loads(f.read_text(encoding='utf-8-sig'))

def under(name):
    f=(ROOT/name).resolve()
    assert f.is_relative_to(ROOT) and f.is_file(), name
    return f

def run():
    p=EP/'previews'
    old=read(p/'ep03_lotus_take132/preview.json')
    current=p/'ep03_lotus_take133/preview.json'
    new=read(current)
    master=under(new['video'])
    src=p/'ep03_lotus_st22_133/preview.json'
    raw=p/'ep03_lotus_raw133/preview.json'
    receipt=read(L/'M023R133/video.json')
    locked=read(L/'review-link.json')
    audit=ROOT/'.audit/video_review'/locked['batch']
    assert locked['batch']==receipt['batch']=='c18d1aa83f3f4c2bac053ef8504bb7b6'
    assert locked['fingerprint']==read(audit/'clicked.json')['digest']
    record=read(audit/'review.json')
    # 视频清单的授权摘要覆盖完整记录，包含创建时间。
    assert hashlib.sha256(json.dumps(record,ensure_ascii=False,sort_keys=True).encode()).hexdigest()==locked['fingerprint']
    plan=record['plan']
    bound=L/'bound/production_checklist.json'
    assert digest(bound)==plan['checklist']
    assert all(digest(under(name))==h for name,h in read(bound)['inputs'].items())
    assert plan['source_hash']==digest(src) and len(plan['rows'])==1
    row=plan['rows'][0]
    assert row['group']==receipt['group']=='M023R133' and row['seconds']==4
    assert row['inputs']==read(src)['seedance']['groups'][0]['inputs']
    assert [z['purpose'] for z in row['inputs']]==['plate','identity','identity','prop','prop']
    assert [z['sha256'] for z in row['inputs']]==receipt['originalInputs']
    deny=plan['previewOnly']+row['previewOnly']
    assert len(deny)==9 and not (set(z['sha256']for z in deny)&set(receipt['originalInputs']))
    assert len(list(audit.glob('[0-9]*.json')))==1
    assert read(audit/'0.json')==read(L/'M023R133/receipt.json')
    assert read(L/'M023R133/status.json')['state']=='success'
    assert read(L/'M023R133/status.json')['credits']==80
    for ref in [src,raw]:
        package=read(ref)
        VisualUsage(ROOT,ref,package).check()
        check(package,ROOT,spatial=True)
    assert receipt['sha']==digest(under(receipt['file']))==read(raw)['sha256']
    proof=read(L/'post/verified.json')
    assert proof['slot']==[1108,1164] and proof['source']==receipt['sha']
    assert digest(L/'post/decision.json')==proof['decision']
    assert proof['segment']==digest(L/'post/ST22.mp4')
    assert proof['unchangedFrames']==4114 and proof['unchangedAudioPackets']==8146
    assert proof['exactFrameComparison'] and proof['decoded']
    assert proof['previous']==old['sha256']==digest(under(old['video']))
    assert proof['output']==new['sha256']==digest(master)==new['seedance']['cutSha256']
    assert new['chapters']==old['chapters'] and new['duration']==old['duration']==173.75
    assert len(old['items'])==len(new['items'])==76
    modified=[j for j,(a,b) in enumerate(zip(old['items'],new['items']),1) if a!=b]
    assert modified==[22]
    for a,b in zip(old['items'],new['items']):
        assert [a[k] for k in ('key','t','end')]==[b[k] for k in ('key','t','end')]
    assert new['items'][21]['key']=='s34_st22'
    assert [round(new['items'][21][k]*24) for k in ('t','end')]==proof['slot']
    groups=new['seedance']['groups']
    assert len(groups)==len(old['seedance']['groups'])==46
    assert [s['item'] for group in groups for s in group['shots']]==list(range(1,77))
    changed=[(x,y)for x,y in zip(old['seedance']['groups'],groups)if x!=y]
    assert len(changed)==1 and changed[0][0]['id']=='M023'
    expected=read(src)['seedance']['groups'][0]
    expected['shots'][0].update(item=22,referenceTime=47.75)
    assert changed[0][1]==expected and expected['inputs']==row['inputs']
    assert hashlib.sha256(row['prompt'].encode('utf8')).hexdigest()==receipt['prompt']==expected['promptSha256']
    labels=new['seedance']['visualUsage']
    assert {z['sha256']for z in labels.values()if z['referenceUse']=='generation-reference'}==set(receipt['originalInputs'])
    assert all(digest(under(k))==entry['sha256'] for k,entry in labels.items())
    assert labels[new['video']]['referenceUse']==labels[new['items'][21]['image']]['referenceUse']=='preview-only'
    tests=read(L/'playback133.json')
    screen=read(L/'full-playback.json')
    served=read(L/'media-verified.json')
    assert digest(current)==tests['focus']['source']==screen['source']==served['source']
    assert screen['sha']==proof['output'] and screen['end'][0:3]==[173.75,True,None]
    assert screen['end'][4:]==[4170,0,1,0,173.75] and screen['end'][3]>0
    assert tests['raw']['source']==digest(raw)
    assert all(x['modeSwitch'] and x['narrow'] and not x['errors'] for x in tests.values())
    assert not served['errors']
    for name,entry in served['files'].items():
        assert entry['status']==200 and entry['sha256']==digest(under(name)),name
    for group in groups:
        assert tests['focus']['prompts'][group['id']]==group['promptSha256']==digest(under(group['promptPath']))
        assert all(under(f['path']).stat().st_size==f['bytes'] and served['files'][f['path']]['sha256']==f['sha256'] for f in group['inputs'])
    assert all(served['files'][j['image']]['kind']=='still' for j in new['items'])
    original=read(EP/'_internal/scene_reviews/s34/0001.json')
    follow=read(EP/'_internal/scene_reviews/s34/0002.json')
    assert follow['issues'][0]['id']==original['issues'][0]['id']
    assert follow['issues'][0]['materials'][0]['videoHash']==receipt['sha']
    assert follow['after']['sha256']==new['sha256'] and follow['before']['sha256']==old['sha256']
    assert read(L/'scene-playback.json')['current']==5
    # 同时保留旧混剪在生成预检里的真实失败，不从历史使用推断许可。
    blocked={}
    for name,version in [('132',old),('133',new)]:
        try:
            check(version,ROOT,spatial=True)
        except ValueError as error:
            blocked[name]=str(error)
    assert blocked.get('132') and blocked.get('132')==blocked.get('133'),blocked
    try:
        VisualUsage(ROOT,current,new).check()
    except ValueError as why:
        denial=str(why)
    else:
        raise AssertionError('历史混剪不能整体通过生成校验')
    return dict(sha256=proof['output'],scope='第 133 版只供播放，逐镜核对，未锁片。',referenceUse='preview-only',
                shot='S34 ST22',batch=receipt['batch'],generationReferences=5,local=9,credits=80,
                raw=receipt['sha'],screenFrames=4170,unchangedShots=75,unchangedOriginalGroups=45,unchangedAudioPackets=8146,
                media=Counter(f['kind']for f in served['files'].values()),prompts=46,
                allNewReferenceChecks=True,historicalSpatialCheck=blocked,wholeCutGenerationBlocked=denial)

if __name__=='__main__':
    if not __debug__:raise SystemExit('请勿关闭断言')
    print(json.dumps(run(),ensure_ascii=False,indent=2))
