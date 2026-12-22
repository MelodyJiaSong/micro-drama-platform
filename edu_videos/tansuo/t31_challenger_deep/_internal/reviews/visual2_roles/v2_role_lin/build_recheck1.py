from pathlib import Path
import json,hashlib,copy,sys
sys.stdout.reconfigure(encoding='utf-8')
w=Path(__file__).parent; topic=w.parents[3]; dest=w.parent/'lin_recheck1.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=w.parent/'lin_report.json'; prior_sha=sha(prior)
assert prior_sha=='89b946411a6749534ba8903a58a3ac5978078fae112392437c04f114570bfd69'
report=json.loads(prior.read_text(encoding='utf-8'))
current={n:sha(topic/n) for n in ['script.md','script.en.md']}
expected={'script.md':'296ce930a2f91242dfd6cafe47be7a000286d521b2da119c1906463a9c483d29','script.en.md':'bc87172c1b2fc820a97560f5a57492391a6f8519a0edd502ebd4acd39cdd26f3'}
assert current==expected,(current,expected)
changes={r['id']:r for r in json.loads((w/'recheck1_work.json').read_text(encoding='utf-8'))}
changes['l02']['d6']='pass|先量出声波往返时间，再算水深，最后合并测量成图；动作与因果连接明确。'
changes['l12']['d3']='pass|旧记录和重建分句交代，Enigma 海山是发现地点专名，来源与地名没有堆在同一嵌套句里。'
changes['l18']['d6']='pass|先指鱼，再说调查记录的地点深度，最后说研究者如何拍到鱼，来源与行动顺次明确。'
new=copy.deepcopy(report)
new['input_sha256']=current
new['review_kind']='targeted recheck inheriting 21 original blind entries; not a new full blind review'
new['prior_report']={'path':'lin_report.json','sha256':prior_sha,'input_sha256':report['input_sha256']}
new['rechecked_ids']=list(changes)
new['method_notes'].append('Recheck1 reads current scripts, inherited own original report, and targeted revised lines plus adjacent dialogue. Original blind fields are inherited unchanged, including restored-Chinese evidence limitations. No new full-episode blind review is claimed.')
for r in new['rows']:
    r['blind_source']={'report':'lin_report.json','sha256':prior_sha,'row':r['id'],'mode':'inherited original blind response, not rerun'}
    if r['id'] in changes:
        p=changes[r['id']]
        r['review_source']={'mode':'targeted_recheck_current_scripts','adjacent_turns_checked':True,'previous_verdict':r['verdict']}
        for key in ['verdict','reason','spoken_reason']:r[key]=p[key]
        r['english_naturalness']={'verdict':p['en_verdict'],'reason':p['en_reason']}
        for i in range(1,7):
            key=f'd{i}'
            if key in p:
                v,reason=p[key].split('|',1);r['talkstyle_zh'][f'D{i}']={'verdict':v,'reason':reason}
        for key in ['suggested_zh','suggested_en']:
            r.pop(key,None)
            if key in p:r[key]=p[key]
    else:
        r['review_source']={'mode':'inherited_unchanged_line','report':'lin_report.json','sha256':prior_sha,'row':r['id'],'scope_note':'No new blind response; original judgment retained. Targeted neighboring changes were checked for dialogue impact.'}
new['summary']={'covered_lines':21,'languages':['zh','en'],'pass':sum(r['verdict']=='pass' for r in new['rows']),'fail':sum(r['verdict']=='fail' for r in new['rows']),'failed_ids':[r['id'] for r in new['rows'] if r['verdict']!='pass'],'overall_verdict':'pass' if all(r['verdict']=='pass' for r in new['rows']) else 'fail','dictionary_check':'not_verified','actual_audio_listening':'not_done','new_full_blind_review':False}
new['evidence']['recheck1_work.json']={'path':'v2_role_lin/recheck1_work.json','sha256':sha(w/'recheck1_work.json')}
dest.write_text(json.dumps(new,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'path':str(dest),'sha256':sha(dest),'summary':new['summary'],'input_sha256':current},ensure_ascii=False))
