"""Validate the current bilingual storyboard and independent evidence, without regeneration."""
import hashlib,json,sys,urllib.parse,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
TOPIC=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools'))
import edu_video

def read(name): return json.loads((TOPIC/name).read_text(encoding='utf-8'))
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    approvals=read('storyboard/frame_approvals.json')
    assert len(approvals)==61
    assert len({a['path'] for a in approvals.values()})==61
    for key,a in approvals.items():
        assert a['status']=='pass' and sha(ROOT/a['path'])==a['sha256'],key
        rp=ROOT/a['review']; assert sha(rp)==a['review_sha256'],key
        rows=json.loads(rp.read_text(encoding='utf-8'))['results']
        assert any(r['verdict']=='pass' and r['sha256']==a['sha256'] for r in rows),key
    result={'approved_unique_frames':len(approvals)}
    for lang in ['zh','en']:
        suffix='' if lang=='zh' else '.en'
        manifest=read(f'audio/preview_manifest{suffix}.json')
        timeline=read('audio/preview/'+('' if lang=='zh' else 'en/')+'timeline.json')
        preview=read(f'audio_preview{suffix}.json')
        planned=[s for c in manifest['scenes'] for s in c['shots']]
        nshots=len(planned)
        actual=timeline['shots']
        expected=[ln for seg in edu_video.Topic(TOPIC,lang).segments() for ln in seg.lines]
        mlines=[ln for s in planned for ln in s['lines']]
        tlines=[ln for s in actual for ln in s['lines']]
        assert [ln.id for ln in expected]==[ln['id'] for ln in mlines]
        assert len(expected)==len(tlines)==89
        assert [s['id'] for s in planned]==[s['id'] for s in actual]
        assert [edu_video.Line(l['id'],l['text']).text for l in mlines]==[l['text'] for l in tlines]
        assert len(actual)==nshots
        assert preview['duration']==timeline['total']==sum(s['duration'] for s in actual)
        assert len(preview['items'])==nshots
        previous_end=0
        for s,p,item in zip(actual,planned,preview['items']):
            assert s['start']==previous_end
            previous_end+=s['duration']
            assert 0<s['duration']<=manifest['defaults']['max'] and not s['over_max']
            assert item['t']==s['start'] and item['end']==previous_end
            assert item['image']==p['image']
            for ln in s['lines']:
                assert 0<=ln['start']<ln['end']<=s['duration']
                assert ln['cer']<=({'zh':.15,'en':.20}[lang])
        images=[s['image'] for s in planned]
        assert len(set(images))==nshots and None not in images
        approved_paths={a['path'] for a in approvals.values()}
        assert set(images)<=approved_paths
        assert not any(Path(i).stem in ('P11','P12','V18C') for i in images)
        s19=[s for s in planned if s['id'].startswith('s19')]
        assert [[l['id'] for l in s['lines']] for s in s19]==[['l76'],['l77','l78','l93']]
        result[lang]={'shots':nshots,'lines':len(tlines),'duration':timeline['total'],'images':len(images),'missing_frames':0,
                      'max_seconds':max(s['duration'] for s in actual),'max_cer':max(l['cer'] for l in tlines),
                      'atom_reveal_seconds':{s['id']:s['duration'] for s in actual if s['id'].startswith('s19')}}
    board=read('storyboard/storyboard.json')
    shots=[s for c in board['scenes'] for s in c['shots']]
    assert len(board['scenes'])==9 and len(shots)==53
    assert sum(s['duration'] for s in shots)==result['zh']['duration']
    for s in shots:
        assert (ROOT/s['framePrompt']).is_file()
        assert s['image']['path'] in approved_paths
    url='http://127.0.0.1:5174/api/file?'+urllib.parse.urlencode({'path':(TOPIC/'storyboard/storyboard.json').relative_to(ROOT).as_posix()})
    served=json.load(urllib.request.urlopen(url,timeout=15))
    assert json.loads(served['content'])==board
    result['http_api']='200; served JSON exactly matches current storyboard'
    result['browser_ui']='本轮未操作浏览器；仅验证当前文件与HTTP API'
    from character_dialogue import CharacterDialogueReview
    CharacterDialogueReview(TOPIC).require_pass()
    result['character_review']='Kai由主代理、Lin由独立Codex逐句代入并复核；89句双语覆盖；不是完整听审或成片审查'
    files=['script.md','script.en.md','claims.json','beats.md','storyboard/storyboard.json','storyboard/build_preview.py',
           'storyboard/frame_approvals.json','audio/preview_manifest.json','audio/preview_manifest.en.json',
           'audio/preview/timeline.json','audio/preview/en/timeline.json','audio_preview.json','audio_preview.en.json']
    result['sha256']={f:sha(TOPIC/f) for f in files}
    (TOPIC/'reviews/character_066/validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='sha256'},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
