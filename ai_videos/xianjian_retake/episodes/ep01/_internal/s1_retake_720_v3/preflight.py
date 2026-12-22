from common_s import *
from PIL import Image
import collections
if not (work/'before.json').exists():shutil.copyfile(drama/'production_checklist.json',work/'before.json')
approval=read(old/'confirmation.json')
assert approval['reply']=='1，可以 2: 可以' and sha(root/approval['review']['path'])==approval['review']['sha256']
new=read(prev/'audio_preview.json')
one=read(ep/'previews/ep01_blocking_v3_s1/audio_preview.json')
assert not any(read(v3/'real.json').values()) and not read(v3/'geometry_labels.json')['issues']
assert len(groups)==8 and len(one['items'])==25 and len(one['cues'])==38 and one['items']==new['items'][:25]
assert [s for x in s1list['groups'] for s in x['shots']]==[x['id'] for x in s1list['shots']]
assert shot_take.stage_resolution({},'final')=='720p'
records={}
for job in s1list['groups']+s1list['shots']:
    k=job['id'];p=pack(k)
    man=read(p/'manifest.json')
    text=(p/'prompt.txt').read_text('utf8')
    assert text.strip()==shot_pack.filled(job['text'],job['refs']).strip() and shot_pack.state(p,job)=='ok'
    duration=int(re.search('时长：(\\d+)秒',text)[1])
    assert '比例：16:9' in text and 4<=duration<=30
    im=[];au=[]
    for r in man['refs']:
        assert '/2_世界观人设/' in r['src'] and sha(root/r['src'])==sha(p/r['file'])==r['sha256']
        f=p/r['upload']
        if r['kind']=='image':
            with Image.open(f) as img:img.verify()
            im.append(r['key'])
        else:
            assert r['kind']=='audio'
            assert approval['voice_samples'][r['key'][1]]['sha256']==r['sha256']
            au.append(r['key'])
    assert len(im)<=9 and len(au)<=3
    if k in groups:print(k,duration,im,au)
    assert not [t for t in (p.parent/'renders').glob('*/generation.json') if read(t)['prompt_sha256']==man['prompt_sha256']]
    assert not [t for t in (p.parent/'renders/.pending').glob('*.json') if read(t)['manifest']['prompt_sha256']==man['prompt_sha256']]
    records[k]=dict(prompt=man['prompt_sha256'],manifest=sha(p/'manifest.json'),duration=duration,images=im,audio=au,uploads=[sha(p/r['upload']) for r in man['refs']])
print('check',shot_take.filming_checks(ep,groups))
a=Path(root/approval['review']['path']).parent/'_internal/zh.srt';b=(root/new['audio']).parent/'zh.srt'
print('subtitle same',sha(a)==sha(b),'audio approval',a,sha(a),sha(b))
def lines(p):return [v for v in p.read_text('utf-8-sig').splitlines() if v.strip() and not v.isnumeric() and '-->' not in v]
print('text delta',[(x,y) for x,y in zip(lines(a),lines(b)) if x!=y][:8])
print('story dialogue',[v['text'] for v in one['cues']])
print('chapter',one['duration'])
save(work/'scope.json',dict(at=stamp(),authorization=auth,previous=approval['scope_evidence'],episode='EP01',scene='S1',primary=groups,packs=records,settings=approval['render_options'],sourcePermission=approval['media_source'],review=approval['review'],previousSubtitles=sha(a),subtitles=sha(b),mix=sha(root/new['audio']),decision='只重拍第一场八段主表演。补镜只在审看发现具体剪接或动作问题后按需提交，S2 及以后不拍。'))

