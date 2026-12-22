from quest import *
def nextaid(q,full=True):
    party=q.party
    for r,v in party.items():
        hp,mhp,mp,mmp=v[1:5]
        need=mhp-hp
        if hp==0:
            for i in (302,301):
                for z,w in party.items():
                    if i in w[11:] and w[1]and w[3]>=(16 if i==301 else 30):return f'H{z}:{i}:{r}'
            for i in (98,97,96,95):
                if i in q.inv:return f'U{i}:{r}'
        if hp and (hp*100<mhp*(90 if full else 59)) and need>20:
            choices=[]
            for z,w in party.items():
                if not w[1]:continue
                for n,cost,l in ((296,6,75),(297,10,150),(298,18,220),(299,40,500),(300,40,300)):
                    if w[3]>=cost+8 and n in w[11:]:
                        m=min(l,need)
                        if n==300:m=sum(min(300,s[2]-s[1])for s in party.values()if s[1])
                        choices.append((m/cost*(0.6+0.4*w[3]/max(w[4],1)),f'H{z}:{n}:{r}'))
            if choices:return max(choices)[1]
            for it in [99,100,61,101,131,102,103]:
                if it in q.inv:return f'U{it}:{r}'
        if full and mp<mmp*.45:
            for it in (104,105,106,107,108,109,110,131):
                if it in q.inv:return f'U{it}:{r}'
def plan(q,token,done):
    if token in ('heal','aid'):return nextaid(q,token=='heal')
    candidates=[]
    for i,v in q.e.items():
        if i in done or not v[6] or v[3]<=0 or not v[4] or v[8]:continue
        x,y=v[1:3]
        description=preview(v[6],64)
        if token in ('loot','clear') and v[4]<4 and ('+'in description or re.search(r'(得到|发现|获得|打开箱子|采得|摘得|找到|捡到|拾得|取得|拿到|打开宝箱)',description)) and '→S' not in description:
            candidates.append((dist(x,y,q.x,q.y),i))
        if token in ('clear','fight') and v[4]>=4 and v[5] and re.match('战[0-9]',description)and '→S' not in description:
            candidates.append((dist(x,y,q.x,q.y),i))
        if token=='talk' and 0<v[4]<4 and v[5] and re.search('[：:]|[？！]|[。～]',description)and '→S' not in description:
            candidates.append((dist(x,y,q.x,q.y),i))
    for _,i in sorted(candidates)[:55]:
        done.add(i)
        a=q.e[i];s=q.searchtargets(i)
        if q.path(s,i,False)!=None:return '~'+str(i)
