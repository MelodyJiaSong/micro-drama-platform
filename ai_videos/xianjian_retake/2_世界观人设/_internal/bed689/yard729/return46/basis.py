from pathlib import Path
import sys,math,collections,json,hashlib,re
e=Path(__file__).resolve().parent;d=e.parents[1];b=d/'m46'
def rd(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
if __name__=='__main__':
    s=rd(e/'yuhang.json');o=s['objects'];det=s['detail'];t=rd(e/'yuhang_after.json')
    print('view',s['view'],'meta',str(s['meta'])[:850])
    print('common props',[(k,v['origin'])for k,v in det.items() if k in ('洗衣桶','水面','汲水桶','提梁','洗衣盆','洗衣盆.001','洗衣盆.002','院东木桶','井石苔痕','门石','西舍 · 南扇','西舍 · 北扇')])
    print('changes',[(k,v[0],v[1])for k,v in o.items() if k in ['门石','洗衣盆.001','洗衣盆','井石苔痕','提梁','汲水桶','洗衣桶']and t['objects'].get(k)!=v])
    print('cameras',[(k,v['origin'],v['camera'])for k,v in det.items()if v['camera'] and k in ['inn_front','inn_side','inn_plan','inn_reverse','inn_wide']])
    for tag in ['yuhang','yuhang_after']:
        print('actor',tag)
        for p in sorted(b.glob(tag+'_actor_*json')):
            if 'branch'in p.name or 'inn'in p.name or 'east'in p.name or 'street' in p.name or 'lane' in p.name:
                a=rd(p);r=collections.defaultdict(list)
                for q in a['trace']:r[q[0]].append(q[2:4])
                print(p.name,a['project']==rd(e/(tag+'.json'))['sha256'],a['poses'],len(a['ground']),len(a['intersections']),[(k,v[0],v[-1]) for k,v in r.items()] if tag=='yuhang'else '')
    gm=collections.defaultdict(list)
    for k,(a,c,r,h,ty,p) in o.items():
        if h or ty not in ['MESH','CURVE']:continue
        if '东' in k and any(x in k for x in ['街','延','路','道','入','竹','巷','开','垛','界'])or ('篱' in k or '竹' in k)and a[1]<-25.8 and c[1]>-27.3:gm[re.sub(r'[\d.]+','',k)].append(k)
    for key,ls in gm.items():
        print(key,len(ls),[tuple(round(f(o[k][j][i]for k in ls),2)for i in range(3))for j,f in enumerate((min,max))])
    print('images',str(rd(b/'inspection/house_yuhang/inn_front.receipt.json'))[:260])
    print('extra',[p.name for p in b.glob('*729*.json')])
    print('mats',[(k,v['mats'])for k,v in det.items()if k in ['洗衣布.001','水面','洗衣盆.001','叠砌井砖','井石苔痕','青石街砖','西舍外墙板','西舍山墙板','草苫','提梁']])
