from pathlib import Path
import copy,hashlib,json,re
B=Path('edu_videos/tansuo/t31_challenger_deep'); D=B/'_internal/reviews/visual2_roles'
src=D/'kai_recheck3.json'; out=D/'kai_resumed_recheck.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(src); old=json.loads(src.read_text(encoding='utf-8')); r=copy.deepcopy(old)
fp={'script.md':'4e387a0712b27880344ce6f235fbb1aa9bf2f08f0e6e5394d689d68ce3f0ea40','script.en.md':'3471609c8edd850525439814073d87f36e15760ce775f8f7e883f9c2dff445e2'}
assert {n:sha(B/n) for n in fp}==fp
rx=re.compile(r'^- (l\d+):\s*\[([^]]+)\]\s*(.+)$',re.M)
scripts={n:rx.findall((B/n).read_text(encoding='utf-8-sig')) for n in fp}
changes=[]
for n,ls in scripts.items():
    current={k:t for k,w,t in ls}; past={}
    for row in old['rows']:
        assert current[row['id']]==row['original'][n]
        for neighbor in row['adjacent_opponent_turns'][n].values():
            if neighbor:past[neighbor['id']]=neighbor['text']
    changes += [{'file':n,'id':k,'previous':v,'current':current[k]} for k,v in past.items() if current[k]!=v]
assert [(x['file'],x['id']) for x in changes]==[('script.md','l18'),('script.en.md','l20')]
r['input_sha256']=fp
r['predecessor_report']={'file':'kai_recheck3.json','sha256':before,'input_sha256':old['input_sha256']}
r['scope']='用户continue后的本人局部文字复核；只看当前双稿与本人kai_recheck3.json。逐字确认凯15句中英均未改，对手近邻仅中文l18和英文l20变动。检查l18→l19→l20→l21；完整15行继承原真实盲写、D1-D6及限制，不重盲、不声称全量新审或实际听审。未改主稿，未读别项审稿、未联网、收费、生成或委派。'
r['source_version_boundaries'].append({'phase':'resumed_recheck_after_reveal','input_sha256':fp,'state':'已揭稿后的局部复核。凯15句中英与kai_recheck3逐字相同；只更新林中文l18、英文l20相邻承接。原盲写历史字段及冻结证据不回填、不覆盖。'})
r['opponent_changes_rechecked']=changes
for row in r['rows']:
    row['inherited_blind_row']['immediate_recheck']='kai_recheck3.json'
    for n,ls in scripts.items():
        i=next(i for i,(k,w,t) in enumerate(ls) if k==row['id'])
        row['adjacent_opponent_turns'][n]={'previous':next(({'id':k,'text':t} for k,w,t in reversed(ls[:i]) if w in ('林','Lin')),None),'next':next(({'id':k,'text':t} for k,w,t in ls[i+1:] if w in ('林','Lin')),None)}
    if row['id']=='l19':
        row['reason']='中文l18现在先说鱼按研究者过去影像还原，再连起另一处地点与八千米水深；研究者、影像、这些鱼的指代明确，仍给出凯提问所需的八千米鱼资料。凯问能否到我们要去的最深处，中文l20直接答不能确定有没有鱼，英文新答nobody’s found clear evidence of fish there保留证据不足而非断言没有。英文there紧接凯刚提的最深目的地，不回指l18八千米处。'
        row['spoken_reason']='“那这些鱼能游到……吗/Can these fish go all the way down…”仍像看过八千米鱼资料后的范围追问。林中文资料引入更连续，英文短答先回应鱼的证据状态再说其他小动物，接得住凯的问句，也没让凯预知答案。这里只复核文字接话，未听音。'
    if row['id']=='l21':
        row['reason']='中文l20未改；英文现先说明没有清楚鱼类证据，再明确other small animals do live there并说到达后看看。凯随即只叫林看海底，l22确认到达并停艇；没有把未知鱼类状态误听成没有生命，也没有在l21声称发现鱼。两版从计划到达寻找转到实际见底仍顺接。'
        row['spoken_reason']='“林，看，海底！/Lin, look! There’s the bottom!”只是把到达时可见目标指出给同伴，能接“到了找找看/when we get there”。凯没有抢着回答鱼类证据问题，林随后确认到达，呼叫仍自然。实际海底画面与音频本次均未核。'
    assert all(row.get(k) for k in ('id','heard_or_seen','intent','natural_zh','natural_en','reason','spoken_reason','verdict'))
assert len(r['rows'])==15 and all(x['verdict']=='pass' for x in r['rows'])
assert {x['id'] for x in r['rows']}=={k for k,w,t in scripts['script.md'] if w=='凯'}
assert sha(src)==before and {n:sha(B/n) for n in fp}==fp
out.write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'report':str(out),'sha256':sha(out),'rows':15,'verdict':r['verdict'],'own_changes':[],'opponent_changes':[(x['file'],x['id']) for x in changes],'input_sha256':fp,'old_report_unchanged':sha(src)==before},ensure_ascii=False,indent=2))
