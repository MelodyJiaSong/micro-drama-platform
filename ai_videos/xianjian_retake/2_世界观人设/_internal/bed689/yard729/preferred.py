from pathlib import Path
import json,math
e=Path(__file__).resolve().parent
v=json.loads((e/'verification.json').read_text('utf8'))
o=json.loads((e/'yuhang.json').read_text('utf8'))['objects']
for k in ['垂柳','柳梢.055','柳梢.056','柳梢.059','砖隙春草','巷边草和井缝草','水面','对门深影']:
    print(k,o[k][:2])
tests=[]
for dx in [0]:
    for dy in [0]:
        spots=[(n,round(x+dx,3),round(y+dy,3),r) for n,x,y,r in (v['states'][0]['tentative'][:4] + [('left-person',5.29,-21.46,.32),('right-person',9.48,-20.54,.32)])]
        allobs={}
        for k,(a,b,turn,hidden,typ,parent)in o.items():
            if hidden or typ not in ['MESH','CURVE'] or b[2]<.1 or a[2]>1.75 or b[0]<4.1 or a[0]>10.8 or a[1]>-18 or b[1]<-23:continue
            if k in ['砖隙春草','巷边草和井缝草']:continue
            for n,x,y,r in spots:
                if a[0]<=x+r and a[1]<=y+r and b[0]>=x-r and b[1]>=y-r and a[2]<=(1.75 if n.endswith('person') else (1.25 if n=='well' else .60)):
                    allobs.setdefault(k,[]).append(n)
        left=min(x-r for n,x,y,r in spots)
        tests.append(dict(spots=spots,candidates=allobs,left=left))
print([(i['spots'][0],i['candidates'],i['left']) for i in sorted(tests,key=lambda i:len(i['candidates']))[:4]])
(e/'preferred.json').write_text(json.dumps(tests,ensure_ascii=False,indent=1),'utf8')

