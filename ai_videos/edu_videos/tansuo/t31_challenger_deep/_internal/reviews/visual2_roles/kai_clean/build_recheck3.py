from pathlib import Path
import copy,hashlib,json,re
B=Path('edu_videos/tansuo/t31_challenger_deep'); D=B/'_internal/reviews/visual2_roles'
src=D/'kai_recheck2.json'; out=D/'kai_recheck3.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(src); old=json.loads(src.read_text(encoding='utf-8')); r=copy.deepcopy(old)
fp={'script.md':'364c027351a1c227aa03eae8887e42d5bc0e5b050841a34d08ec54b711f02db9','script.en.md':'0792148c3ca8cc961c646edd250cdffb1333ae4a3a1b7f60846bb747a5edfc4c'}
assert {n:sha(B/n) for n in fp}==fp
rx=re.compile(r'^- (l\d+):\s*\[([^]]+)\]\s*(.+)$',re.M)
scripts={n:rx.findall((B/n).read_text(encoding='utf-8-sig')) for n in fp}
changes=[]
for n,ls in scripts.items():
    current={k:t for k,w,t in ls}
    past={}
    for row in old['rows']:
        assert current[row['id']]==row['original'][n]
        for neighbor in row['adjacent_opponent_turns'][n].values():
            if neighbor:past[neighbor['id']]=neighbor['text']
    changes += [{'file':n,'id':k,'previous':v,'current':current[k]} for k,v in past.items() if current[k]!=v]
assert [(x['file'],x['id']) for x in changes]==[('script.md','l20')]
r['input_sha256']=fp
r['predecessor_report']={'file':'kai_recheck2.json','sha256':before,'input_sha256':old['input_sha256']}
r['scope']='R3局部文字复核；仅当前双稿与本人kai_recheck2.json。独立逐字确认凯15句中英全部未改，近邻林话轮比对仅l20中文改变。复核l19→l20→l21的问答及指代；继承原冻结证据，非重盲、非听审。未修改主稿、未收费或委派。'
r['source_version_boundaries'].append({'phase':'recheck3_after_reveal','input_sha256':fp,'state':'已揭稿局部文字复核。凯15句中英与kai_recheck2逐字相同，仅林l20中文变化；保留原15句盲写历史字段，不回填新稿。'})
r['opponent_changes_rechecked']=changes
for row in r['rows']:
    row['inherited_blind_row']['immediate_recheck']='kai_recheck2.json'
    for n,ls in scripts.items():
        i=next(i for i,(k,w,t) in enumerate(ls) if k==row['id'])
        row['adjacent_opponent_turns'][n]={'previous':next(({'id':k,'text':t} for k,w,t in reversed(ls[:i]) if w in ('林','Lin')),None),'next':next(({'id':k,'text':t} for k,w,t in ls[i+1:] if w in ('林','Lin')),None)}
    if row['id']=='l19':
        row['reason']='l18先给另一地点八千米鱼记录，凯问这些鱼能否到本次最深目的地。l20中文现直接答“现在还不能确定，那里有没有鱼”，其中“那里”紧接凯刚说的最深处，指代不退回l18八千米地点；后半说明有别的小动物，仍能引出到达后观察。英文未改。'
        row['spoken_reason']='“那这些鱼能游到我们要去的最深处吗/Can these fish go all the way down…”仍是由已知八千米记录自然追问更深范围。林用能不能确定直接回答，既不许诺这些鱼能到，也不要求凯预知鱼类证据状态。此次只判文字接话，未实际听音。'
    if row['id']=='l21':
        row['reason']='l20中文在不能确定最深处有没有鱼后，立刻说明那里有别的小动物、到了找找看。凯接着只呼叫林看海底，l22确认到达并停艇；凯既未声称看见鱼，也没把鱼类未确定听成海底没有生命。英文问答未改。'
        row['spoken_reason']='“林，看，海底！/Lin, look! There’s the bottom!”让同伴注意到达时可见海床，和前面“到了找找看”可以顺接；这句不抢答鱼的问题，也不硬复述林的证据限定。海底画面仍需另行核验，本次无听审。'
    assert all(row.get(k) for k in ('id','heard_or_seen','intent','natural_zh','natural_en','reason','spoken_reason','verdict'))
assert len(r['rows'])==15 and all(x['verdict']=='pass' for x in r['rows'])
assert sha(src)==before and {n:sha(B/n) for n in fp}==fp
out.write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'report':str(out),'sha256':sha(out),'rows':15,'verdict':r['verdict'],'own_changes':[],'opponent_changes':changes,'input_sha256':fp,'old_report_unchanged':sha(src)==before},ensure_ascii=False,indent=2))
