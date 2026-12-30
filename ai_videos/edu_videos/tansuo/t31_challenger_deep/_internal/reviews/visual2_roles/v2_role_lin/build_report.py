from pathlib import Path
import hashlib,json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
w=Path(__file__).parent
topic=w.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
original=json.loads((w/'blind.json').read_text(encoding='utf-8'))
assert sha(w/'blind.json')==(w/'blind.sha256').read_text().strip()
restoration=json.loads((w/'blind_zh_from_tool_calls.json').read_text(encoding='utf-8'))
assert [x['id'] for x in original['rows']]==[x['id'] for x in restoration]
for row,recovered in zip(original['rows'],restoration):
    row.update(recovered)
original['recovery']={
    'original_frozen_sha256':sha(w/'blind.json'),
    'reason':'PowerShell default pipeline encoding replaced Chinese characters with question marks before Python stdin read; English and line ordering were preserved.',
    'source':'Chinese strings transcribed verbatim from this agent session pre-reveal tool-call arguments. Original blind.json and blind.sha256 retained unchanged.',
    'recovered_after_reveal':True,
    'limitation':'Recovered Chinese has no independent pre-reveal filesystem hash; tool-call transcript is the surviving pre-reveal evidence.'
}
(w/'blind_restored.json').write_text(json.dumps(original,ensure_ascii=False,indent=2),encoding='utf-8')
fingerprints={n:sha(topic/n) for n in ['script.md','script.en.md']}
assert fingerprints==original['input_sha256'],'Current scripts changed'
work=json.loads((w/'review_work.json').read_text(encoding='utf-8'))
assert [x['id'] for x in work]==[x['id'] for x in original['rows']]
rows=[]
for blind,review in zip(original['rows'],work):
    dimensions=review.pop('dims')
    review['talkstyle_zh']={f'D{i}':dict(zip(['verdict','reason'],s.split('|',1))) for i,s in enumerate(dimensions,1)}
    review['english_naturalness']={'verdict':review.pop('english_verdict'),'reason':review.pop('english_reason')}
    review['dictionary_verification']={'status':'not_verified','reason':'No lookup_dictionary MCP tool is available in this session; no dictionary claims or lookup were fabricated.'}
    rows.append({**blind,**review})
ids=re.findall(r'^- (l\d+):\s*\[林\]',(topic/'script.md').read_text(encoding='utf-8-sig'),re.M)
assert ids==[r['id'] for r in rows] and len(rows)==21
out={
    'review_version':2,'worker_id':'/root/v2_role_lin','improv_worker_id':'/root/v2_lin_writer','runtime':'codex','character':'林','independent':True,'status':'complete',
    'review_materials':['script.md','script.en.md'],'rewrite_first':True,'input_sha256':fingerprints,
    'review_mode':'text-only character embodiment and bilingual spoken-style review; no audio generation, reading-aloud performance, or listening audit performed',
    'method_notes':[
        'Only current script.md and script.en.md were read as review materials. Method skills and validator source were read for procedure and schema; research, contexts, beats, improv and other reports were not read.',
        'Blind stage advanced one Lin line at a time, showing current scene heading and latest previous Kai line. No future Lin line was read before its own blind response was frozen.',
        'First advance initially displayed the just-frozen l02 as the previous turn. It was already frozen; harness was then corrected to display latest Kai only. No un-frozen Lin original was exposed.',
        'With no current non-dialogue visuals supplied by the allowed scripts, continuing Lin turns sometimes have sparse blind cues. Blind wording is an independent response, not a factual replacement for the script.',
        'Chinese blind text suffered a pipeline encoding failure. Recovery and evidence limitations are declared explicitly in blind_restored.json; original frozen files remain unchanged.',
        'Chinese D1-D6 and English naturalness are recorded separately. D4 flag is not treated as a pass. Dictionary verification was unavailable, not claimed complete.'
    ],
    'evidence':{n:{'path':'v2_role_lin/'+n,'sha256':sha(w/n)} for n in ['blind.json','blind.sha256','blind_zh_from_tool_calls.json','blind_restored.json','review_work.json','work.py']},
    'summary':{'covered_lines':21,'languages':['zh','en'],'pass':sum(r['verdict']=='pass' for r in rows),'fail':sum(r['verdict']=='fail' for r in rows),'failed_ids':[r['id'] for r in rows if r['verdict']=='fail'],'overall_verdict':'fail','dictionary_check':'not_verified','actual_audio_listening':'not_done'},
    'rows':rows
}
target=w.parent/'lin_report.json'
target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'report':str(target),'sha256':sha(target),'summary':out['summary'],'input_sha256':fingerprints},ensure_ascii=False,indent=2))
