from pathlib import Path
import json,re,collections
e=Path(__file__).parent;b=e.parents[1]/'m43'
def rd(p):return json.loads(p.read_text('utf-8-sig'))
s=rd(e/'yuhang.json');t=rd(e/'yuhang_after.json')
for tag in ['yuhang','yuhang_after']:
 q=rd(b/(tag+'_sweep729.json')); print('sweep',tag,[(k,str(v)[:168])for k,v in q['components'].items()if '西舍'in k])
q=s['objects'];g=collections.defaultdict(list)
for k,(a,c,r,h,ty,p) in q.items():
 if h or ty not in ['MESH','CURVE','EMPTY']:continue
 if '西舍' in k or '茅' in k or ('门' in k and a[1]<-13 and a[0]<-6 and a[1]>-23) or (a[0]<16 and c[0]>4 and a[1]<-25.8 and c[1]>-27.3 and c[2]>.2 and a[2]<1.8):g[re.sub(r'[\d.]+','',k)].append(k)
for key,ls in g.items():
 if len(key)>19:continue
 print(key,len(ls),[tuple(round(f(q[k][j][i] for k in ls),2)for i in range(3))for j,f in enumerate((min,max))])
print('common',s['objects']['西舍 · 南扇'],s['objects']['西舍 · 北扇'])
print('events',collections.Counter(x['collections'][0]for x in s['detail'].values() if x['collections']and'事件'in x['collections'][0]))
print('delta',[k for k in s['detail']if s['objects'][k]!=t['objects'].get(k)][:10])
