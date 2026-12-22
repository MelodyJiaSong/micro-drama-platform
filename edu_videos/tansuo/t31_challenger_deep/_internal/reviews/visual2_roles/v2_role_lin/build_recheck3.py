from pathlib import Path
import json,hashlib,copy,re,sys
sys.stdout.reconfigure(encoding='utf-8')
w=Path(__file__).parent;topic=w.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=w.parent/'lin_recheck2.json';prior_sha=sha(prior)
assert prior_sha=='ff79d8b2c5dfa14bab57765bce258ec952c7ce3d7819f95a2307f1eab1f6e695'
assert sha(w.parent/'lin_report.json')=='89b946411a6749534ba8903a58a3ac5978078fae112392437c04f114570bfd69'
current={n:sha(topic/n) for n in ['script.md','script.en.md']}
expected={'script.md':'67f7826d67faaf6d2428caa336aa3b3aa3e88ab55ebf00522291d9d34580c331','script.en.md':'0792148c3ca8cc961c646edd250cdffb1333ae4a3a1b7f60846bb747a5edfc4c'}
assert current==expected,(current,expected)
old=json.loads(prior.read_text(encoding='utf-8'));report=copy.deepcopy(old)
patches={r['id']:r for r in json.loads((w/'recheck3_work.json').read_text(encoding='utf-8'))}
report['input_sha256']=current
report['review_kind']='targeted third recheck; valid original blind evidence inherited; no new full blind review'
report['prior_report']={'path':'lin_recheck2.json','sha256':prior_sha,'input_sha256':old['input_sha256']}
report['rechecked_ids']=list(patches)
report['delta_scope']={'changed_ids':list(patches),'adjacent_dialogue_read':True,'unchanged_rows_inherited_from':'lin_recheck2.json','new_blind_stage':False}
report['method_notes'].append('Recheck3 reviewed seven changed focal lines and adjacent dialogue in current scripts, and inherited own prior valid report entries. No other reviews, improvisation, network, paid services, audio performance or listening were used. Blind intent remains original; current_intent records the present recheck. Chinese blind restoration and dictionary limitations remain declared. Source reconstruction labels and scientific claims were not independently verified here.')
for row in report['rows']:
    key=row['id'];row['review_history']=row.get('review_history',[])+[{'report':'lin_recheck2.json','sha256':prior_sha,'row':key,'review_source':row.get('review_source')}]
    if key in patches:
        p=patches[key]
        for k in ['verdict','reason','spoken_reason','current_intent']:row[k]=p[k]
        row['current_intent_source']='Third targeted current-script recheck; original blind intent field preserved unchanged.'
        row['english_naturalness']={'verdict':'pass','reason':p['en_reason']}
        row['chinese_naturalness']={'verdict':p['verdict'],'reason':p['spoken_reason']}
        for dim,reason in p.get('dims',{}).items():row['talkstyle_zh'][dim]={'verdict':'pass','reason':reason}
        row['review_source']={'mode':'targeted_third_recheck_current_scripts','adjacent_turns_checked':True,'previous_verdict':next(r['verdict'] for r in old['rows'] if r['id']==key)}
        for k in ['suggested_zh','suggested_en']:
            row.pop(k,None)
            if k in p:row[k]=p[k]
    else:
        row['review_source']={'mode':'inherited_unchanged_from_recheck2','report':'lin_recheck2.json','sha256':prior_sha,'row':key,'scope_note':'Prior valid blind evidence and judgment inherited; neighboring focal edits read for dialogue impact. No new blind review.'}
failures=[r['id'] for r in report['rows'] if r['verdict']!='pass']
report['summary']={'covered_lines':21,'languages':['zh','en'],'targeted_current_recheck':len(patches),'inherited':21-len(patches),'pass':21-len(failures),'fail':len(failures),'failed_ids':failures,'overall_verdict':'fail' if failures else 'pass','dictionary_check':'not_verified','actual_audio_listening':'not_done','new_full_blind_review':False}
report['evidence']['recheck3_work.json']={'path':'v2_role_lin/recheck3_work.json','sha256':sha(w/'recheck3_work.json')}
assert len(report['rows'])==21
dest=w.parent/'lin_recheck3.json'
dest.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'path':str(dest),'sha256':sha(dest),'input_sha256':current,'summary':report['summary']},ensure_ascii=False))
