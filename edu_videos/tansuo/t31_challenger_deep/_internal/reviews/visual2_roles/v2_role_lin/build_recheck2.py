from pathlib import Path
import json,hashlib,copy,re,sys
sys.stdout.reconfigure(encoding='utf-8')
w=Path(__file__).parent;topic=w.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=w.parent/'lin_recheck1.json'; prior_sha=sha(prior)
assert prior_sha=='d1d72112e1a7da315fc195d8a94cdbe8641a6fda75321ea9ff1e565cd089595a'
original=w.parent/'lin_report.json'
assert sha(original)=='89b946411a6749534ba8903a58a3ac5978078fae112392437c04f114570bfd69'
current={n:sha(topic/n) for n in ['script.md','script.en.md']}
expected={'script.md':'cb092d8bdb126aba583aa8aadcba60cb4f346f32e0d278e7dffd3a7397abe8b5','script.en.md':'a52f402ecc6b6ca13c66a6aa67039a4d2310957c26c853bbce72f54a9fdd047a'}
assert current==expected,(current,expected)
old=json.loads(prior.read_text(encoding='utf-8'));report=copy.deepcopy(old)
patches={r['id']:r for r in json.loads((w/'recheck2_work.json').read_text(encoding='utf-8'))}
current_intents={
 'l02':'我想让凯知道，看不到海底时能用声波往返时间测深，并把测量合成地图。',
 'l08':'我想先确认凯看到的鱼腹亮点是鱼自己发光，再让他辨认发光器的位置。',
 'l09':'我想把凯的观看角度换到鱼下方，让他明白腹部亮度如何减少黑影和被发现的机会。',
 'l12':'我想调出别处水母观察给凯看，并说明研究者在哪里、多深拍到它。',
 'l14':'我想回应凯等待猎物的猜测，用展开触手的姿态说明为何有这种可能，而不把推测当成捕获事实。',
 'l15':'我想告诉凯，我还想继续看看更深处有什么动物。',
 'l17':'我想先解释舱内气压为什么不随外压变化，再邀请凯看泡沫杯模拟说明外压对气泡的作用。',
 'l18':'我想接着水压话题，告诉凯更深处仍有鱼，并分享研究者在他处八千米用诱饵装置拍到的狮子鱼记录。',
 'l20':'我想让凯知道最深处还没有确认见鱼的记录，同时邀请他到达后寻找其他小动物。',
 'l24':'我想回答凯如何测灯外海底，说明测量结果加入地图，并区分快放与真实逐片测量。',
 'l27':'我想告诉凯放大后看到的动物叫什么、属于哪类，以及研究者曾见过的大小。',
 'l29':'我想确认下沉碎屑是这些动物的一部分食物，同时说明途中损失与顺坡进入海沟的另一条食物路径。',
 'l31':'我想回答杯子和动物受压为何不同，并说明主要含水不代表细胞不受高压影响，细胞也已适应压力。',
 'l33':'我想先让凯知道板块指什么，再用太平洋板块下弯并移到另一块下面解释海沟形成。',
 'l34':'我想带凯返航，先解释配重是艇下面的重物，再说明放掉后变轻上浮。',
 'l36':'我想只确认已经替凯保存录像，直接完成他的请求。'
}
report['input_sha256']=current
report['review_kind']='targeted second recheck inheriting original blind entries; not a new full blind review'
report['prior_report']={'path':'lin_recheck1.json','sha256':prior_sha,'input_sha256':old['input_sha256']}
report['rechecked_ids']=list(patches)
report['method_notes'].append('Recheck2 examined current bilingual scripts and own existing reports only, including 14 requested focal lines and l08/l14 whose previous Kai wording changed. No new full blind stage, research, other reviewers, improvisation, payment, network, audio generation or listening was used. Original blind and restored-Chinese limitations remain unchanged. Visual reconstruction labels and source facts were not independently verified in this spoken-style review.')
for row in report['rows']:
    key=row['id']
    row['review_history']=row.get('review_history',[])+[{'report':'lin_recheck1.json','sha256':prior_sha,'row':key,'review_source':row.get('review_source')}]
    if key in patches:
        p=patches[key]
        row['verdict']='pass';row['reason']=p['reason'];row['spoken_reason']=p['spoken_reason']
        row['current_intent']=current_intents[key]
        row['current_intent_source']='Targeted current-script embodiment; original intent field remains the inherited pre-reveal blind intent.'
        row['english_naturalness']={'verdict':'pass','reason':p['en_reason']}
        for dimension,reason in p.get('dims',{}).items():row['talkstyle_zh'][dimension]={'verdict':'pass','reason':reason}
        row['review_source']={'mode':'targeted_second_recheck_current_scripts','adjacent_turns_checked':True,'previous_verdict':next(r['verdict'] for r in old['rows'] if r['id']==key)}
        for k in ['suggested_zh','suggested_en']:row.pop(k,None)
    else:
        row['review_source']={'mode':'inherited_unchanged_from_recheck1','report':'lin_recheck1.json','sha256':prior_sha,'row':key,'scope_note':'Existing blind response and judgment inherited; no new full blind review. Neighboring focal changes checked for dialogue impact.'}
report['summary']={'covered_lines':21,'languages':['zh','en'],'targeted_current_recheck':len(patches),'inherited':21-len(patches),'pass':sum(r['verdict']=='pass' for r in report['rows']),'fail':sum(r['verdict']!='pass' for r in report['rows']),'failed_ids':[r['id'] for r in report['rows'] if r['verdict']!='pass'],'overall_verdict':'pass','dictionary_check':'not_verified','actual_audio_listening':'not_done','new_full_blind_review':False}
report['evidence']['recheck2_work.json']={'path':'v2_role_lin/recheck2_work.json','sha256':sha(w/'recheck2_work.json')}
assert len(report['rows'])==21
assert all(set(['heard_or_seen','intent','natural_zh','natural_en','reason','spoken_reason'])<=r.keys() for r in report['rows'])
dest=w.parent/'lin_recheck2.json'
dest.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'path':str(dest),'sha256':sha(dest),'input_sha256':current,'summary':report['summary']},ensure_ascii=False))
