from pathlib import Path
import json,hashlib,math,collections,re
e=Path(__file__).parent;d=e.parents[1]; b=d/'m43';g=e.parent/'game'
def rd(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
states=[]
for tag in ['yuhang','yuhang_after']:
 o=rd(e/(tag+'.json'));xy=o['objects'];det=o['detail']
 ac=rd(b/(tag+'_actor_inn.json')); br=rd(b/(tag+'_actor_branch.json'));crt=rd(b/(tag+'_court729.json'))
 states.append(dict(sha256=o['sha256'],lib=o['libraries'],parts=crt['parts'],fnames=list(crt.keys())))
 print(tag,o['sha256'],o['libraries'],len(xy),list(crt.keys()))
 for data in (ac,br):
    tr=data['trace'];kd=collections.defaultdict(list)
    for q in tr:kd[q[0]].append(q[2:4])
    print('actor',data['project']==o['sha256'],len(tr),len(data['ground']),len(data['intersections']), [(k,v[0],v[-1]) for k,v in kd.items()] if tag=='yuhang' else '')
 if tag=='yuhang':
    print('court',[(r['object'],r['origin'])for r in crt['parts']])
    print('cert',str({k:str(v)[:185]for k,v in crt.items()if k not in ['parts','project']})[:620])
    for k,m in det.items():
        if not re.search('^(水面$|门石$|井石苔痕|洗衣(盆|桶|布)|提梁|院东木桶|汲水桶|井绳)|提梁|^茅.*(门|洞)|^井后|^茅屋|^茅房|^苔|^旧井|^小屋|^竹篱',k)or re.search(r'\.\d+',k)and not k.startswith(('洗衣','提梁')):continue
        print(k,m['origin'],xy[k][:2],xy[k][3],m['collections'][:2],str(m['props'])[:75],m['mats'][:1])
print('delta',states[0]['parts']==states[1]['parts'])
(e/'comparison.json').write_text(json.dumps(states,ensure_ascii=False,indent=1),'utf8')
