from pathlib import Path
import json,hashlib,copy,sys
sys.stdout.reconfigure(encoding='utf-8')
w=Path(__file__).parent;topic=w.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=w.parent/'lin_recheck3.json';prior_sha=sha(prior)
assert prior_sha=='9416a1b8e410332884033d52846cbebc2a6141f0b72d66067f3e38e45e78a98a'
current={n:sha(topic/n) for n in ['script.md','script.en.md']}
expected={'script.md':'364c027351a1c227aa03eae8887e42d5bc0e5b050841a34d08ec54b711f02db9','script.en.md':'0792148c3ca8cc961c646edd250cdffb1333ae4a3a1b7f60846bb747a5edfc4c'}
assert current==expected,(current,expected)
old=json.loads(prior.read_text(encoding='utf-8'));report=copy.deepcopy(old)
report['input_sha256']=current
report['review_kind']='targeted fourth recheck of l20 and adjacent turns; no new blind stage'
report['prior_report']={'path':'lin_recheck3.json','sha256':prior_sha,'input_sha256':old['input_sha256']}
report['rechecked_ids']=['l20']
report['delta_scope']={'changed_ids':['l20'],'adjacent_dialogue_read':['l18','l19','l21','l22'],'unchanged_rows_inherited_from':'lin_recheck3.json','new_blind_stage':False}
report['method_notes'].append('Recheck4 read actual current l20 and its adjacent dialogue in both scripts and inherited own prior report. The current Chinese ends 到了找找看, without an explicit 我们; judgment follows the actual SHA-bound text. Only l20 judgment is updated. Original blind response, Chinese restoration evidence limitation, unavailable dictionary verification, and absence of actual audio listening remain unchanged. Scientific source verification is outside this local spoken-style recheck.')
for row in report['rows']:
    key=row['id'];row['review_history']=row.get('review_history',[])+[{'report':'lin_recheck3.json','sha256':prior_sha,'row':key,'review_source':row.get('review_source')}]
    if key=='l20':
        row['verdict']='pass'
        row['current_intent']='我想直接告诉凯，现在不能确定最深处有没有鱼，不把未知当作绝对没有；随后邀请到达后找其他小动物。'
        row['current_intent_source']='Current l20 local recheck; original blind intent field is retained unchanged.'
        row['reason']='我接凯问这些鱼能否到目的地，先说现在不能确定那里有没有鱼，再转向已知还有别的小动物。这里由凯上一句明确锚定最深处，不会指回八千米记录地点。前句不再是鱼类发现的名词报告，也没有套一长段确认看见结构；后接凯看见海底，寻找动物的邀请能继续。'
        row['spoken_reason']='我会先对凯说‘现在还不能确定’，用正常停顿再把不确定的事情说成‘那里有没有鱼’。这两小口都是日常答问的说法，没有让他先解一个抽象发现名词，也没有把人、确认、在哪里见过叠成嵌套句。‘不过那里有别的小动物’把注意力转到可找的对象，实际稿的‘到了找找看’省略我们，在两人同行的情境里仍是自然邀请。英文原句仍用 no one has confirmed seeing 保留观测限定，既有主语和动作，又没有绝对断言无鱼；无需为中英表面同构重写。'
        row['chinese_naturalness']={'verdict':'pass','reason':'现在还不能确定加那里有没有鱼分成自然答问节奏；没有确定的鱼类发现已删除，到了找找看是两人同行中的自然主语省略。'}
        row['english_naturalness']={'verdict':'pass','reason':'Unchanged no one has confirmed seeing remains a direct person-and-action statement of the observation limit, followed by a natural invitation to find small animals.'}
        reasons={
            'D1':'直接说明目前不确定，不暗示已证明无鱼；邀请寻找动物也按字面。',
            'D2':'不确定与其他动物的转折有内容用途，没有装饰性对照或格言。',
            'D3':'用确定、有没有鱼和找找看这些日常词，没有报告式名词串或长嵌套。',
            'D4':'那里由凯紧邻句的我们要去的最深处显式锚定；是否有鱼标明未知，别的小动物与鱼区别清楚。',
            'D5':'不确定范围、可寻找的其他动物和到达后行动各有信息，省略我们不损害指称。',
            'D6':'先回答是否能确定有鱼，再说其他动物，最后约定到达后寻找，答问与行动顺序合理。'
        }
        row['talkstyle_zh']={k:{'verdict':'pass','reason':v} for k,v in reasons.items()}
        row['review_source']={'mode':'targeted_fourth_recheck_current_scripts','adjacent_turns_checked':True,'previous_verdict':'fail'}
        for k in ['suggested_zh','suggested_en']:row.pop(k,None)
    else:
        assert row['verdict']=='pass'
        row['review_source']={'mode':'inherited_unchanged_from_recheck3','report':'lin_recheck3.json','sha256':prior_sha,'row':key,'scope_note':'Existing judgment and blind evidence inherited, not rereviewed as a new blind stage. Adjacent dialogue checked only for l20 impact.'}
report['summary']={'covered_lines':21,'languages':['zh','en'],'targeted_current_recheck':1,'inherited':20,'pass':21,'fail':0,'failed_ids':[],'overall_verdict':'pass','dictionary_check':'not_verified','actual_audio_listening':'not_done','new_full_blind_review':False}
report['evidence']['build_recheck4.py']={'path':'v2_role_lin/build_recheck4.py','sha256':sha(w/'build_recheck4.py')}
assert len(report['rows'])==21
dest=w.parent/'lin_recheck4.json'
dest.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'path':str(dest),'sha256':sha(dest),'input_sha256':current,'summary':report['summary']},ensure_ascii=False))
