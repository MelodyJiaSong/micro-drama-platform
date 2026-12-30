from baseline import *
import numpy as np
from PIL import Image
def handles(k,save=False):
    f,m=info(1001,k)
    lo=m['last']-15;hi=m['last']-1
    bg=f.frame(m['last']-25)
    result=[]
    for i in range(lo,hi+1):
        b=f.frame(i)[:158,:142].copy()
        d=np.any(b!=bg[:158,:142],axis=2);b[~d]=0
        y,x=np.where(np.all(b==[152,180,188],axis=2))
        result.append((i,f.ts[i],(f.ts[i]-m['t']+520)/20,tuple(zip(map(int,x),map(int,y)))))
    print(k,m['first'],m['last'],[len(t[-1]) for t in result])
    if save:
        d=card(1001)/'ref'
        f.sheet(d/'斜行复核.png',list(range(lo,hi+1)),5,1.85,crop=(12,8,137,129),title=f'{k}   /    斜行段 · 检查柄和横格')
        with (d/('柄端_'+k+'.tsv')).open('w',encoding='utf8',newline='') as stream:
            writer=csv.writer(stream,delimiter='\t')
            writer.writerow(['F','game_ms','Unity F','柄横格特征点 x,y'])
            writer.writerows(result)
    f.close();return [z[-1] for z in result]
if __name__=='__main__':
    a=handles('yu_base',True)
    for k in ['yu_probe','yu_weapon166','yu_weapon169','yu_weapon184','yu_post05']:
        b=handles(k,k=='yu_probe')
        print(k,b==a)
