"""制作现场全幅索引，保留事件所在瞬间和台词最后一字，供逐张校正。"""
from evidence import *
from collections import defaultdict
from scan import plate,open_take
import sys
folder129=HOME/'work'/'observe129'
def grid(source,ns,src='baseline',label=None):
    f=open_take(src,source)
    try:
        ns=list(dict.fromkeys(n for n in ns if 0<=n<f.n))
        for j in range(0,len(ns),16):
            target=folder129/((label or source)+'_'+str(j//16)+'.png')
            plate(f,ns[j:j+16],target,4)
            print(target.name,len(ns[j:j+16]))
    finally:f.close()
def candidates():
    ix=defaultdict(list)
    for cue,key,title,fields in rows:
        ns,labels=decode(fields)
        ix[key].extend(ns)
    for key,ns in ix.items():
        pairs=[s.split('\t') for s in (HOME_R/'baseline'/key/'selection.tsv').read_text('utf8').splitlines()]
        options=[int(a[1])+len(a[-1])-1 for a in pairs if a[3]=='msg' and a[-1] and not a[-1].endswith('：') and any(abs(n-int(a[1]))<=12 for n in ns)]
        grid(key,sorted(set(ns+options)))
if __name__=='__main__':
    if len(sys.argv)==1:candidates()
    for a in sys.argv[1:]:
        name,nums=a.split('=')
        grid(name,list(map(int,nums.split(','))),label='pick_'+name)
