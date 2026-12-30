from lab import *
from recamera import controls
snow='G..... G222222222222222222222233'
cliff='G33333333333333333333333333'
normal=':.lx.hdddr...x.g.a G...... done'
def game(key,save,command,zone='takes'):
    name=run(key,save,command,zone,original='meter',verbose=False)
    with Frames(name) as f:
        print(key,'rc',read(name/'capture.json')['rc'],f.n,[(i,k,a,b,q)for t,k,a,b,q,i in f.events if k in ('begin_magic','key_error','result','pocket','received','coins','after','suspend')][:27],flush=True)
    return name
def clips(n,key,extra=0,raw=False):
    f,m=info(n,key);end=min(m['stop']+extra,f.events[-1][0]);f.close()
    write_raw(n,key,False,stop=end)
def steals():
    for key,save,command in (
        ('long_four','winecast/1',snow+' :.lx.hddd..x.x.g'*4+' :.lx.hddrr...x.g.a G...... done'),
        ('long_cliff','@ready34',cliff+' :.lx.hdddd..x.x.g'*3+' '+normal),
        ('long_back','@ready34',cliff+' :.lx.hdddd..x.rx.g'*2+' '+normal),
        ('long_middle','@ready34',cliff+' :.lx.hdddd..x.rrx.g'*2+' '+normal)):
        game(key,save,command)
def comparisons():
    for name,select in [('plain',None),('gang','drr'),('zui','ddddrr'),('feng','dddddr'),('protect','dr'),('bing','d')]:
        cast=(':gg' if select is None else ':.lx.h'+select+'..x.x.g')
        # No automatic ally attacks during the measured windows. Controlled attack on the next turn.
        game(name+'_probe','@ready34',cliff+' '+cast+' :.x.x.g'+(' :gg'*10)+' '+normal)
        if not select:continue
        game(name+'_rear','@ready34',cliff+' :.lx.h'+select+'..x.rx.g'+' :gg :gg '+normal)
if __name__=='__main__':
    for i in sys.argv[1:]:
        if i=='steals':steals()
        elif i=='cycles':comparisons()
