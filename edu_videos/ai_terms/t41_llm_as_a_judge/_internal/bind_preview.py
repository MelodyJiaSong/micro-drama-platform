"""Bind evidence only for the reviewed educational audio preview, never for release."""
from pathlib import Path
import hashlib, json, sys

topic=Path(__file__).resolve().parents[1]
root=topic.parents[2]
sys.path[:0]=[str(root/'tools'),str(root)]
from tools.production_checklist import ProductionChecklist
from tools.edu_video import Topic
from tools import edu_review

r=topic/'_internal/reviews/engineering'
line=r.parent/'engineering_r3'
experts=r.parent/'script_r4'
read=lambda path:json.loads(path.read_text('utf-8-sig'))
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
rel=lambda path:path.relative_to(root).as_posix()
assert root==Path.cwd()
assert read(line/'roster.json')['state']=='已收轮'
assert read(line/'roster.json')['verdict'].startswith('通过')
assert edu_review.material_fingerprint(line,topic)==read(line/'roster.json')['materials']
assert '必改 0 · 存疑 0' in (experts/'issues.md').read_text('utf8')
assert read(r/'lab/result.json')['source_sha256']==sha(topic/'practice.html')
files=[topic/f for f in ['script.md','script.en.md','timeline.json','timeline.en.json','scenes/data.json',
       'scenes/data.py','package.json','learning.json','claims.json','判分提示词.md','特效分镜.md','research.md','practice.html']]
files+=list((topic/'scenes/web').glob('*.html'))+[topic/'scenes/web/_lib.js']
files+=[topic/'_internal'/f for f in ('voice_batch.py','pickup.py','resume.py','declutter.py','listen.py','fxboards.py',
                                     'breaks.json','captions.py','cards.py','lab.py','verify_audio.py','test_lab.py','test_player.py','offline.cjs')]
files+=[r/'judge_input.txt',r/'judge_output.md']
for lang in ('zh','en'):
    t=Topic(topic,lang)
    folder=topic/'audio/preview_engineering'/('' if lang=='zh' else 'en')
    dest=topic/('audio_preview.json' if lang=='zh' else 'audio_preview.en.json')
    assert sha(dest)==sha(folder/'manifest.json')
    m=read(dest)
    ok=read(r/f'listening_{lang}.json')
    assert sha(root/m['audio'])==ok['sha256'] and ok['unvoiced']==[] and not ok['rate_alerts']
    assert sha(root/ok['transcript'])==ok['transcript_hash']
    for w in [390,1360]:
        log=read(r/f'player/live_{lang}_{w}.json')
        assert log['ended'] and not log['errors'] and log['chapters']==6
        if w>700:assert log['asset_sha_verified'] and len(log['slots'])==26
    files+=[dest,folder/'preview.srt',folder/'timeline.json',folder/'manifest.json',root/m['audio'],
            t.lines_dir/'gen.json',t.lines_dir/'takes.json',t.lines_dir/'_internal/records.json',
            root/ok['transcript'],folder/'compare.json']
    files.extend(root/x['image'] for x in m['items'])
    for item in ok['remote_compare']:
        path=t.wav(item['id'])
        assert sha(path)==item['sha256']
        files.append(path)
        if item['edited']:files.append(t.lines_dir/f"{item['id']}_s1.wav")
    files.extend((t.lines_dir/'batches').glob('pickup_*/review.json'))
required={
  'vision':('软件工程师首句得到定义，能按四步建立并验收一次评分。',[topic/'learning.json',topic/'script.md',r/'production.txt']),
  'story':('同一条评论贯穿两种判据、判定校验和留题验收，已复核改稿。',[experts/'issues.md',line/'结果.md',r/'production.txt']),
  'dialogue':('双语口播单审完成，发声提示与剪接均经混音及远程转写核对。',[line/'reports/voice_zh__a.md',line/'reports/voice_en__a.md',r/'listening_zh.json',r/'listening_en.json',r/'production.txt']),
  'audience':('独立软件工程观众完整盲读当前台词，能复述三类结果，无必改。',[r/'audience.md',line/'materials/voice_zh.md']),
  'truth':('核过 SQLite、原批次盲评及虚拟标签边界，提示词与配套练习同步。',[experts/'reports/factcheck.md',topic/'claims.json',topic/'research.md',r/'judge_output.md',topic/'scenes/data.json',r/'lab/result.json']),
  'filming':('每版六章、二十六段，双语静帧和实时时间轴版式复核通过，特效仅设计。',[line/'reports/screen_zh__a.md',line/'reports/screen_en__a.md',topic/'特效分镜.md',r/'player/live_zh_1360.json',r/'player/live_en_1360.json',r/'production.txt']),
  'assets':('同一频道音色，核对 42 段入混音源、52 张图、远程转写与音轨。',[r/'listening_zh.json',r/'listening_en.json',r/'tts_receipts.json',r/'production.txt']),
}
pc=ProductionChecklist()
previous=read(topic/'production_checklist.json')
assert previous['items']['release']['status']=='pending' and previous['items']['audio']['status']=='pending'
if '--check' not in sys.argv:
    pc.bind(topic, sorted({rel(f) for f in files}))
    for key,(note,evidence) in required.items():
        pc.complete(topic,key,[rel(f) for f in evidence],'Codex · 教学试听核验',note)
state=pc.load(topic)
pc.current(topic,state)
assert set(state['inputs'])=={rel(f) for f in files}
for key,item in state['items'].items():
    if key in required:
        assert item['status']=='complete'
        assert all(sha(root/name)==value for name,value in item['evidence'].items())
    else:assert item['status']=='pending' and key in ('audio','release')
print('Current',len(state['inputs']),'artifacts verified, 7/9 complete; audio and release pending.')
