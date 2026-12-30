from replay import *
run('cottage28b',['0'*10,'111','111','0','1','3'],(5,10))
run('align',['0000','0000','0000','333','222','33','00','1','222','00','33','2222','3','1'],(5,))
e=root
q=json.loads((e/'yuhang.json').read_text('utf8'));a=json.loads((e/'yuhang_after.json').read_text('utf8'))
o=q['objects'];o2=a['objects']
print('scale',q['units'],q['scale'])
import re,collections
groups=collections.defaultdict(list)
for k,v in o.items():
    x,y,z=v[0];b,c,d=v[1]
    if b< -16 or x>13 or c< -33 or y> -13 or v[3] or v[4]!='MESH':continue
    if any(a in k for a in ['门','檐下','巷','竹笆','小屋','柴','板壁','茅','对街','木墙','院墙','铺地','压脚','垛','坡','小房','棚','墙角','洗衣','水桶','院东','盆中水','栅','晾','石井','桶','洗衣布']) and '桶板' not in k:
        groups[re.sub(r'[0-9.-]+','',k)].append(k)
for k,ls in groups.items():
    bbox=[[round(f(o[t][i][j]for t in ls),2)for j in range(3)]for i,f in enumerate([min,max])]
    print(len(ls),k,bbox,'Δ',sum(o[t]!=o2.get(t) for t in ls))
print('anch',json.loads((e.parent/'m38/yuhang_layout.json').read_text('utf8'))['inn']['anchors'].keys())
print('views',str(json.loads((e.parent/'m38/yuhang_layout.json').read_text('utf8'))['inn']['views'])[:540])
