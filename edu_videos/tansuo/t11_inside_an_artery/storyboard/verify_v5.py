"""Verify current episode sources and derived preview links, without granting review approval."""
import json,re,hashlib
from pathlib import Path
SB=Path(__file__).resolve().parent;T=SB.parent;ROOT=T.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
plan=read(SB/'shot_plan.json');board=read(SB/'storyboard.json');mapping=read(T/'script_shots.json');direction=read(SB/'visual_direction.json')
assert plan['version'].startswith('v9') and board['version']==direction['version']==plan['version']
assert board['source_sha256']==hashlib.sha256((SB/'shot_plan.json').read_bytes()+(SB/'visual_direction.json').read_bytes()).hexdigest()
shots=[s for c in plan['scenes'] for s in c['shots']];bshots=[s for c in board['scenes'] for s in c['shots']]
ids=[s['id'] for s in shots];assert len(ids)==len(set(ids))==27 and len(plan['scenes'])==8
assert [s['id'] for s in bshots]==ids==[m['shot'] for m in mapping['shots']]
assert {'V14','V15','V16'}<=set(ids) and not {'L01','L02','L16','L17'}&set(ids)
for s,b in zip(shots,bshots):
 dialogue=[{k:v for k,v in d.items() if k!='_id'} for d in s['dialogue']]
 assert dialogue==b['dialogue']
 assert (ROOT/b['image']['path']).is_file()
 if b['previewVideo']:assert (ROOT/b['previewVideo']).is_file()
 assert (ROOT/b['framePrompt']).is_file()
 native=b['nativeAudio'];assert native['provider']=='seedance' and not native['externalTtsInFinal']
 assert native['mode']==('extract_native_audio_only' if s['id'] in direction['web_shots'] else 'retain_native_video_audio')
 for key,text_key in [('prompt','text'),('promptEn','text_en')]:
  prompt=(ROOT/native[key]).read_text(encoding='utf-8')
  assert 'Seedance' in prompt and 'TTS' in prompt
  for line in s['dialogue']:assert line[text_key] in prompt
native_manifest=read(SB/'native_audio_manifest.json')
assert native_manifest['provider']=='seedance' and not native_manifest['external_tts_in_final']
assert [s['id'] for s in native_manifest['shots']]==ids
for link in board['links']:assert (ROOT/link['path']).is_file(),link
regex=re.compile(r'^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$',re.M)
lines={lg:regex.findall((T/f'script{suffix}.md').read_text(encoding='utf-8')) for lg,suffix in [('zh',''),('en','.en')]}
assert [x[0] for x in lines['zh']]==[x[0] for x in lines['en']]
assert [x[0] for x in lines['zh']]==[lid for m in mapping['shots'] for lid in m['lines']]
for lg,suffix in [('zh',''),('en','.en')]:
 expected=[d['text' if lg=='zh' else 'text_en'] for s in shots for d in s['dialogue']]
 assert [x[2] for x in lines[lg]]==expected
 for name in (f'audio/preview_manifest{suffix}.json',f'audio/preview_manifest{suffix}.candidate.json'):
  mf=read(T/name);assert mf['source_sha256']==board['source_sha256'] and mf['script_sha256']==sha(T/f'script{suffix}.md')
  emitted=[d for c in mf['scenes'] for s in c['shots'] for d in s['lines']]
  assert [(x['id'],x['text']) for x in emitted]==[(x[0],x[2]) for x in lines[lg]]
  assert [s['id'] for c in mf['scenes'] for s in c['shots']]==ids
  assert mf['preview_audio_only'] and 'Seedance原生配音' in mf['status']
  assert '外部TTS仅作整集听感预览' in mf['final_audio_policy']
 timeline=read(T/f'audio/preview{"/en" if lg=="en" else ""}/timeline.json')
 timed={s['id']:s for s in timeline['shots']}
 assert timeline['total']==sum(s['duration'] for s in timeline['shots'])
 assert timed['V38']['duration']==13
 for s in shots:
  source=next(x for c in mf['scenes'] for x in c['shots'] if x['id']==s['id'])
  expected_duration=s['duration_estimate'+('_en' if lg=='en' else '')]
  assert source['min']==expected_duration and timed[s['id']]['duration']==expected_duration
  prompt=(SB/'video_prompts'/('en' if lg=='en' else '')/(s['id']+'.txt')).read_text(encoding='utf-8')
  directive=next(line for line in prompt.splitlines() if line.startswith('分段生成安排'))
  groups=re.findall(r'第(\d+)/(\d+)段（([\d.]+)–([\d.]+)秒）：(.*?)(?=；第\d+/\d+段|\n)',directive+'\n')
  assert groups and [int(g[0]) for g in groups]==list(range(1,len(groups)+1))
  assert all(int(g[1])==len(groups) for g in groups)
  assert all(float(g[3])-float(g[2])<=15 for g in groups),(lg,s['id'],groups)
  assert float(groups[-1][3])==timed[s['id']]['duration']
  native=next(x for x in native_manifest['shots'] if x['id']==s['id'])
  parts=[p for g in native['segment_timings'][lg] for p in g['lines']]
  for line in timed[s['id']]['lines']:
   own=[p for p in parts if p['source_text']==line['text']]
   assert own and own[0]['start']==line['start'] and own[-1]['end']==line['end'],(lg,s['id'],line)
   cursor=0
   for part in own:
    assert part['text']==line['text'][cursor:cursor+len(part['text'])] or line['text'].find(part['text'],cursor)>=cursor,(lg,s['id'],part)
    cursor=line['text'].find(part['text'],cursor)+len(part['text'])
    containing=[g for g in groups if float(g[2])<=part['start'] and part['end']<=float(g[3])+1e-6]
    assert len(containing)==1 and part['text'] in containing[0][4],(lg,s['id'],part)
claims=read(T/'claims.json')['claims'];known={c['id']:c for c in claims}
for s,m in zip(shots,mapping['shots']):
 assert s['claims']==m['claims']
 for cid in s['claims']:
  assert cid in known and s['id'] in known[cid]['shots']
  assert set(m['lines'])<=set(known[cid]['lines'])
for c in claims:assert set(c['shots'])<=set(ids)
sc=read(T/'script_claims.json');assert sc['source_sha256']==sha(T/'claims.json')
assert sc['script_sha256']=={f'script{suffix}.md':sha(T/f'script{suffix}.md') for suffix in ('','.en')}
web_carriers=sum(s['audio_use']=='extract_native_audio_only' for s in native_manifest['shots'])
assert web_carriers==5
report={'status':'source, mapping and link checks passed; independent review not granted',
 'version':plan['version'],'scenes':len(plan['scenes']),'shots':len(ids),'lines_per_language':len(lines['zh']),
 'estimated_seconds_zh':sum(s['duration_estimate'] for s in shots),
 'estimated_seconds_en':sum(s['duration_estimate_en'] for s in shots),
 'native_audio':{'provider':'seedance','shots':len(native_manifest['shots']),'external_tts_in_final':False,'web_audio_carriers':web_carriers},
 'input_sha256':{str(p.relative_to(T)):sha(p) for p in [SB/'shot_plan.json',SB/'visual_direction.json',SB/'storyboard.json',SB/'native_audio_manifest.json',T/'script.md',T/'script.en.md',T/'claims.json',T/'script_shots.json',T/'script_claims.json',T/'research/factcheck_r1.md',T/'research/angles/biology_scale.md']}}
out=T/'reviews/evidence_v9/source_check.json';out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
