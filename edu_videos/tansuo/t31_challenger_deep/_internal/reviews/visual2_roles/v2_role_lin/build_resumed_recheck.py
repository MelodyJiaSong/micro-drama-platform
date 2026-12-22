from pathlib import Path
import json,hashlib,copy,re,sys
sys.stdout.reconfigure(encoding='utf-8')
w=Path(__file__).parent;topic=w.parents[3]
sha_bytes=lambda b:hashlib.sha256(b).hexdigest()
sha=lambda p:sha_bytes(p.read_bytes())
prior=w.parent/'lin_recheck4.json';prior_sha=sha(prior)
assert prior_sha=='6a3785acb789b4127f485ae748b3654438ac2a9b967933af6329b5c35917cedf'
old=json.loads(prior.read_text(encoding='utf-8'))
expected={'script.md':'4e387a0712b27880344ce6f235fbb1aa9bf2f08f0e6e5394d689d68ce3f0ea40','script.en.md':'3471609c8edd850525439814073d87f36e15760ce775f8f7e883f9c2dff445e2'}
current={n:sha(topic/n) for n in expected}
assert current==expected,(current,expected)
# Exact old sentences come from this agent's own earlier SHA-bound reads in this conversation.
# No previous script file, other review, or improvisation is opened.
prior_lines={
 'script.md':('l18','- l18: [林] 更深的地方水压还要大，但也有鱼在那里生活。你看这条狮子鱼，这是按另一次调查的记录还原的。那次调查在马里亚纳海沟的另一个地点。那里差不多八千米深。研究者放了诱饵，用相机拍到了这些鱼。'),
 'script.en.md':('l20',"- l20: [Lin] So far, no one has confirmed seeing fish at the deepest point we're heading to. But there are other small animals there. Let's see what we can find when we arrive.")
}
checks={};line_hashes={}
for name,(key,previous_line) in prior_lines.items():
    raw=(topic/name).read_bytes();pattern=rb'^- '+key.encode()+rb':[^\r\n]*'
    match=list(re.finditer(pattern,raw,re.M));assert len(match)==1
    reverted,count=re.subn(pattern,lambda m:previous_line.encode('utf-8'),raw,count=1,flags=re.M)
    assert count==1
    assert sha_bytes(reverted)==old['input_sha256'][name],(name,'Unexpected changes beyond designated sentence',sha_bytes(reverted))
    checks[name]={'changed_id':key,'current_line':match[0].group().decode('utf-8'),'prior_line_from_own_conversation':previous_line,'reverted_sha256':sha_bytes(reverted),'matches_prior_report_input':True,'proof':'Replacing only this sentence with its previous exact text reconstructs the entire previous script SHA-256 byte for byte.'}
    line_hashes[name]={m[1].decode():sha_bytes(m[0]) for m in re.finditer(rb'^- (l\d+):[^\r\n]*',raw,re.M)}
report=copy.deepcopy(old)
report['input_sha256']=current
report['review_kind']='resumed targeted recheck of Chinese l18 and English l20; no new full blind or listening review'
report['prior_report']={'path':'lin_recheck4.json','sha256':prior_sha,'input_sha256':old['input_sha256']}
report['rechecked_ids']=['l18','l20']
report['delta_scope']={'changed_by_language':{'zh':['l18'],'en':['l20']},'adjacent_dialogue_read':['l16','l17','l19','l21','l22'],'unchanged_rows_inherited_from':'lin_recheck4.json','new_blind_stage':False,'byte_exact_verification':checks}
report['current_script_line_sha256']=line_hashes
report['method_notes'].append('Resumed review reads current bilingual scripts and own lin_recheck4 only. Two previous exact sentences already recorded in this agent conversation were used to reverse the designated replacements in memory; the result reproduced each complete prior-script SHA-256, proving no other bytes changed. No previous script file or other review/improvisation was opened. Original blind intent/evidence and Chinese encoding-restoration limitations remain inherited. This is a local textual spoken-style recheck, not a new blind stage, source fact audit or audio listening.')
for row in report['rows']:
    key=row['id'];row['review_history']=row.get('review_history',[])+[{'report':'lin_recheck4.json','sha256':prior_sha,'row':key,'review_source':row.get('review_source')}]
    if key=='l18':
        row['verdict']='pass'
        row['current_intent']='我想接住外压话题，给凯看依据旧影像还原的狮子鱼，并分别说清原拍摄地点、深度和诱饵相机方法。'
        row['current_intent_source']='Resumed local recheck; original blind intent remains unchanged.'
        row['reason']='中文改成照着研究者拍到的影像还原，来源主体更明确；他们在哪处拍到、那里多深，紧接在同句说清，最后补当时用诱饵和相机的方法。l17 外压演示到此句更深压力、再到 l19 鱼能否到最深处，逻辑桥仍完整。英文未变，继承有效判断。'
        row['spoken_reason']='我先说更深水压更大却有鱼生活，再用‘你看这条’邀请凯看观察记录。‘照着研究者以前拍到的影像还原’只有一层来源关系，能正常一口说；‘他们是在……另一处拍到这些鱼的’回答在哪里，‘当时他们放了诱饵，用相机……’则回答怎样拍到。两次提拍鱼分别承载地点和方法，属于同一观察的不同信息，不是把已经解释完的意思换词再念。那里差不多八千米紧贴原观察地点，后面凯的最深处问题因此有来由。段落较长但各句有具体对象和动作，不需抢快说。'
        row['chinese_naturalness']={'verdict':'pass','reason':'以研究者和拍到影像说明还原来源；地点、深度、方法依次有完整动作承接，拍到的复用服务不同信息。'}
        row['english_naturalness']={'verdict':'pass','reason':'Unchanged from the valid prior report: the pressure bridge, recreation boundary, filmed location, depth and bait/camera method remain separate clear clauses.'}
        row['talkstyle_zh'].update({
          'D2':{'verdict':'pass','reason':'两次拍到分别带出原地点和诱饵相机方法，没有为整齐而重复整个结论。'},
          'D3':{'verdict':'pass','reason':'还原来源只有一层普通关系，诱饵和相机直接命名物件；未引入新制作术语。'},
          'D4':{'verdict':'pass','reason':'他们明确指研究者，另一处及那里指原拍摄地点，八千米不指当前艇所处深度。'},
          'D5':{'verdict':'pass','reason':'来源、地点、深度和方法各增信息，不能删除其中整句而保持信息不变。'},
          'D6':{'verdict':'pass','reason':'先以压力桥接观察，再说还原来源、原地点深度，最后方法，后接凯问更深处自然。'}
        })
        row['review_source']={'mode':'resumed_targeted_recheck','changed_language':'zh','unchanged_language':'en','adjacent_turns_checked':True,'previous_verdict':'pass'}
    elif key=='l20':
        row['verdict']='pass'
        row['current_intent']='我想告诉凯，迄今还没有那里的鱼的明确证据，但那里确有其他小动物，邀请到达后一起找。'
        row['current_intent_source']='Resumed local recheck; original blind intent remains unchanged.'
        row['reason']='英文改成 nobody\'s found clear evidence，直接说当前证据范围，避免多层地点和确认看见的挂接。there 由凯上一句目的地最深处锚定；other small animals do live there 突出可找对象，后接凯喊看见海底，邀请有实际延续。中文未变，沿用已通过的不能确定有没有鱼的口语判断。'
        row['spoken_reason']='我能先对凯说 So far, nobody\'s found clear evidence of fish there；So far 保留当前所知的时间边界，nobody\'s found 用人和动作直接说证据情况，不需要他先解析一串 confirmed sightings 名词或嵌套位置。But other small animals do live there 用 do 给与鱼不同的已知状态自然强调，Let\'s see what we find when we get there 是同行者的行动邀请。there 三次都指凯刚说的目的地，各句分别说明证据、其他动物、到达行动，不是为了修辞重复同一信息。中文的‘到了找找看’仍是自然同行主语省略。'
        row['english_naturalness']={'verdict':'pass','reason':'So far plus nobody\'s found is a direct conversational evidence statement; do live naturally emphasizes other known animals, and the final arrival invitation follows Kai\'s question.'}
        row['chinese_naturalness']={'verdict':'pass','reason':'Unchanged Chinese retains the prior valid direct uncertainty answer and shared search invitation.'}
        row['review_source']={'mode':'resumed_targeted_recheck','changed_language':'en','unchanged_language':'zh','adjacent_turns_checked':True,'previous_verdict':'pass'}
    else:
        assert row['verdict']=='pass'
        row['review_source']={'mode':'inherited_unchanged_from_recheck4','report':'lin_recheck4.json','sha256':prior_sha,'row':key,'scope_note':'Only designated sentence replacements exist by complete-file SHA reconstruction; prior valid judgment and blind evidence inherited.'}
report['summary']={'covered_lines':21,'languages':['zh','en'],'targeted_current_recheck':2,'inherited':19,'pass':21,'fail':0,'failed_ids':[],'overall_verdict':'pass','dictionary_check':'not_verified','actual_audio_listening':'not_done','new_full_blind_review':False,'only_designated_two_sentence_changes_verified':True}
report['evidence']['build_resumed_recheck.py']={'path':'v2_role_lin/build_resumed_recheck.py','sha256':sha(w/'build_resumed_recheck.py')}
assert len(report['rows'])==21
dest=w.parent/'lin_resumed_recheck.json'
dest.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'path':str(dest),'sha256':sha(dest),'input_sha256':current,'summary':report['summary']},ensure_ascii=False))
