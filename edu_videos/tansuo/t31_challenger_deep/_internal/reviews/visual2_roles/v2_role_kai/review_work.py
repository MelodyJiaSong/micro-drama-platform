from pathlib import Path
import json, re, hashlib, sys

ROOT=Path(__file__).resolve().parents[4]
WORK=Path(__file__).resolve().parent
def read_script(name):
    scene=''; rows=[]
    for line in (ROOT/name).read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('## '): scene=line[3:]
        m=re.match(r'- (l\d+): \[([^]]+)\] (.*)',line)
        if m: rows.append(dict(id=m[1],character=m[2],text=m[3],scene=scene))
    return rows
ZH=read_script('script.md'); EN=read_script('script.en.md')
KAI=[r for r in ZH if r['character']=='凯']
def frame(n):
    r=KAI[n]; idx=ZH.index(r)
    prior=next((x for x in reversed(ZH[:idx]) if x['character']=='林'),None)
    eid={x['id']:x for x in EN}
    return dict(id=r['id'],scene=r['scene'],previous_lin_zh=prior['text'] if prior else None,previous_lin_en=eid.get(prior['id'],{}).get('text') if prior else None)
def main():
    state=WORK/'blind_work.json'
    data=json.loads(state.read_text(encoding='utf-8')) if state.exists() else {'worker_id':'/root/v2_role_kai','method_limitation':'格式探测时屏蔽凯原句，但提前暴露林l02/l03/l06/l08/l09/l11；严格未来隔离不满足，不能冒充严格盲审。未见凯原句措辞。','rows':[]}
    if len(sys.argv)>1 and sys.argv[1]=='append':
        row=json.loads(sys.stdin.read()); current=frame(len(data['rows']))
        row['id']=current['id']; row['blind_prompt']=current; data['rows'].append(row)
        state.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    n=len(data['rows'])
    if n<len(KAI): print(json.dumps(frame(n),ensure_ascii=False,indent=2))
    else:
        digest=hashlib.sha256(state.read_bytes()).hexdigest()
        (WORK/'blind_frozen_receipt.json').write_text(json.dumps({'sha256':digest,'rows':n,'frozen_before_reveal':True},indent=2)+'\n',encoding='utf-8')
        print('FROZEN '+digest)
if __name__=='__main__': main()
