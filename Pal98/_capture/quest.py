from guide import *
import argparse,sys,itertools,traceback,tempfile
from functools import lru_cache
from types import SimpleNamespace
from time import perf_counter
os.chdir(here)
dirs=((-16,8),(-16,-8),(16,-8),(16,8))
def metric(x,y,xx,yy):return abs(x-xx)+2*abs(y-yy)
def dist(x,y,xx,yy):return max(abs(x-xx)//16,abs(y-yy)//8)
def tile(x,y):return x//32,y//16,int(bool(x%32))
@lru_cache(maxsize=240)
def walk(k):
    mat=np.load(here/'walk'/f'{k}.npy')
    blocked=(mat&8192)>0
    return {(int(x)*32+int(h)*16,int(y)*16+int(h)*8) for y,x,h in zip(*np.where(blocked))}
def mask(t,m):
    x0,y0=t
    for h in range(-m,m+1):
        for v in range(-m,m+1):
            if abs(h)+abs(v)<2*m-1 and not (h+v)%2:yield(x0+h*16,y0+v*8)
def roleid(r):return word(36+r)
def fmt(e):return f'{e[0]}/{e[1]}/{e[2]}'
def readpic(d):
    p=(d/'screen.pal').read_bytes()
    z=Image.frombytes('P',(320,200),p[1024:])
    z.putpalette(np.frombuffer(p[:1024],np.uint8).reshape(256,4)[:,:3].tobytes());return z
def summarize(log,c=140):
    t=[]
    for m,a,b,d in log:
        if m=='msg':t.append(msgs[a])
        if m=='choice':t.append('【是】'if b else '【否】')
        if m=='shop':t.append(f'[{m}{a}]')
        if m=='battle':t.append(f'[战{a}]')
        if m=='result':t.append(f'[{["","败","逃","胜","终","撤"][a]if 0<=a<6 else a} exp{b} +{d}文]')
        if m=='missing':t.append('缺'+word(a))
    s=''.join(t)
    return s if len(s)<=c else s[:c//2]+'…'+s[-c//2:]
class Block(Exception):pass
class Quest:
    def __init__(self,folder='run',slot=0,capture=False):
        self.folder=here/folder
        self.p=subprocess.Popen([here/'pal_rec.exe',str(slot),str(int(capture))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,cwd=self.folder,bufsize=65536)
        self.log=[];self.turns=[];self.moves=[];self.scene=0;self.f=0;self.cap=capture;self.e={}
    def send(self,cmd='',view=False,echo=True):
        if cmd:self.moves.extend(cmd.splitlines())
        buf=('V1\n'if echo else'V0\n')+(cmd+'\n' if cmd else '')+('P\n' if view else '')+'?\n'
        self.p.stdin.write(buf.encode('ascii'));self.p.stdin.flush()
        got=False
        while True:
            line=self.p.stdout.readline()
            if not line:
                rc=self.p.wait()
                if rc==0 and any(i[0]=='complete' for i in self.log):raise Block('通关完成')
                raise Block(f'game closed: {rc}')
            line=line.strip()
            if not line:continue
            k=line[:1]
            if k==b'!':
                tag,a,b,c=line[1:].split()
                if tag not in (b'step',b'box'):self.log.append((tag.decode(),int(a),int(b),int(c)))
            elif k==b'@':
                self.f,self.scene,self.x,self.y,self.dr,self.ent,self.time,self.cash,self.map,self.music,self.pal,self.night,self.bats=map(int,line[1:].split())
                self.e={};self.party={};self.inv={};got=True
            elif got and k==b'p':
                row=list(map(int,line[1:].split()));self.party[row[0]]=row[1:]
            elif got and k==b'i':
                x=iter(map(int,line[1:].split()));self.inv=dict(zip(x,x))
            elif got and k==b'e':
                row=list(map(int,line[1:].split()));self.e[row[0]]=row
            elif got and k==b'.':break
        if view:readpic(self.folder).resize((640,400),0).save(here/'now.png')
    def close(self):
        if self.p.poll() is None:
            self.p.stdin.write(b'Q\n'); self.p.stdin.close();self.p.wait(timeout=5)
    def clean(self):
        for _ in range(16):
            if not self.ent:return
            self.send('G.')
        raise Block('enter loop')
    def blocks(self,target,avoid):
        blocked=walk(self.map).copy();danger=set()
        for i,(_,x,y,s,m,a,p,h,v,d) in self.e.items():
            if s>=2:blocked.add((x,y))
            if i==target or m<4 or s<=0 or not p or v or scr[p][0]==0:continue
            if avoid==0:continue
            if avoid==1 and a and '→S' not in preview(p) and '战' in preview(p):continue
            if avoid==2 and a and '→S' not in preview(p):continue
            if avoid==3 and a:continue
            if avoid==4 and '→S' not in preview(p):continue
            danger.update(mask((x,y),m-3))
        return blocked,danger
    def searchtargets(self,t,face=0):
        _,x,y,s,m,a,p,*_=self.e[t]
        if m>=4 and not face:
            return {(u,v):[0,1,2,3] for u in range(x//16*16-16*m,x//16*16+16*m,16) for v in range(y//8*8-8*m,y//8*8+8*m,8) if (u//16+v//8)%2==0 and metric(x,y,u,v)<(m-4)*32+16}
        tx,ty,h=tile(x,y)
        x,y=tx*32+16*h,ty*16+8*h
        m=(face if face else m)
        if m>3:m=1
        spots=defaultdict(list)
        for d,(dx,dy) in enumerate(dirs):
            for q in range(min(13,max(2,m*6-4))):
                if q==0:
                    if face:continue
                    u,v=x,y
                else:
                    j=(q-1)//3;k=(q-1)%3
                    u=x-dx*(j+(1,0,2)[k]);v=y-dy*(j+(1,2,0)[k])
                if d not in spots[u,v]:spots[u,v].append(d)
        if face:return spots
        occupied=defaultdict(list)
        for i,(_,x,y,s,m,a,p,h,v,d) in self.e.items():
            if s>0 and 0<m<4:occupied[tile(x,y)].append((i,m))
        def found(u,v,d):
            dx,dy=dirs[d]
            for q in range(13):
                if q==0:tx,ty=u,v
                else:
                    j,k=divmod(q-1,3)
                    tx=u+dx*(j+(1,0,2)[k]);ty=v+dy*(j+(1,2,0)[k])
                for i,m in occupied.get(tile(tx,ty),()):
                    if q<m*6-4:return i
        return {pt:a for pt,ds in spots.items()if (a:=[d for d in ds if found(*pt,d)==t])}
    def path(self,spots,t=-1,strict=True):
        start=self.x,self.y
        for av in [5,1,2,4,0]:
            obs,danger=self.blocks(t,av)
            if not strict and av==0:break
            if not any(q not in obs|danger or q==start for q in spots):continue
            todo=deque([(self.x,self.y,self.dr,'')])
            visited={start}
            while todo:
                x,y,dr,seq=todo.popleft()
                if (x,y)in spots:
                    ds=spots[x,y]
                    if dr in ds:return seq
                    for d in ds:
                        dx,dy=dirs[d]
                        if (x+dx,y+dy)in obs:return seq+str(d)
                for d in (dr,(dr+1)%4,(dr+3)%4,(dr+2)%4):
                    dx,dy=dirs[d];u=x+dx;v=y+dy
                    if not (160<=u<1856 and 96<=v<2048):continue
                    q=u,v
                    if q in obs or q in danger:continue
                    if q in spots and d in spots[q]:return seq+str(d)
                    if q not in visited:
                        visited.add(q);todo.append((u,v,d,seq+str(d)))
        return None
    def travel(self,i,face=0,spot=None,optional=False):
        sc=self.scene;stuck=0
        for trial in range(70):
            if self.scene!=sc:raise Block(f'S{sc}→{self.scene} interrupted on {i}')
            if not spot:
                if i not in self.e:raise Block(f'no #{i} here')
                v=self.e[i]
                if v[3]<=0 and not face:raise Block(f'#{i} off')
                if v[4]==0 and not face:raise Block(f'#{i} inactive')
                touch=v[4]>=4 and not face
                goals=self.searchtargets(i,face)
            else:goals={spot:[0,1,2,3]};touch=False
            path=self.path(goals,i,not optional)
            if path is None:
                if not trial and not optional:self.send('G....');continue
                raise Block('unreachable '+str(i if not spot else spot))
            if path:
                x,y=self.x,self.y;last=len(self.log);old=self.bats
                size=26 if trial<2 else 8 if trial<6 else 3
                self.send('G'+path[:size])
                self.clean()
                if not face and any(ev in ('touch','search') and a==i for ev,a,_,_ in self.log[last:]):return
                if (self.x,self.y)==(x,y) and not (self.x,self.y)in goals:
                    stuck+=1;self.send('G..')
                    if stuck>=5:raise Block(f'blocked to {i}')
                continue
            if face or spot:return
            last=len(self.log)
            self.send('G.'if touch else'Gx')
            self.clean()
            if any(ev in ('touch','search') and a==i for ev,a,_,_ in self.log[last:]):return
            if trial>6:raise Block('miss '+str(i))
        raise Block('replan loop '+str(i))
    def run(self,t):
        t=t.strip();old=len(self.log);oldf=self.f
        if not t:return
        optional=t.startswith('~');t=t.lstrip('~')
        k=t[0];args=t[1:].split(':')
        try:
            if k.isdigit():self.travel(int(t),optional=optional)
            elif k=='f':self.travel(int(args[0]),int(args[1]) if len(args)>1 else 1)
            elif k=='g':self.travel(-1,spot=tuple(map(int,args)))
            elif k=='w':self.send('G'+'.'*int(t[1:]))
            elif k=='r':self.send('G'+t[1:])
            elif k=='h':self.send('Gx')
            elif k in 'UEBCMLSKAH':self.send(k+' '.join(args))
            elif k=='s':
                if int(args[0])!=self.scene:raise Block(f'expected {t}')
            else:raise Block(f'bad command {t}')
            self.clean()
        except Block:
            if not optional or self.p.poll()!=None:raise
        return self.log[old:]
    def head(self):
        return f'[{self.f} S{self.scene} M{self.map} {self.x},{self.y}/{self.dr} ¥{self.cash} 战{self.bats} {self.time/60000:.1f}min] '+ ' '.join(f'{r}Lv{v[0]} {v[1]}/{v[2]} {v[3]}/{v[4]}'for r,v in self.party.items())
    def info(self,detail=True,hidden=False):
        print(self.head())
        print(' '.join(f'{i}{word(i)}×{n}'for i,n in sorted(self.inv.items())))
        if detail:
            print(' '.join(f'{r}:'+' '.join(f'{i}{word(i)}'for i in v[5:]if i)for r,v in self.party.items()))
            obs,danger=self.blocks(-1,1)
            seen={(self.x,self.y)}
            queue=deque(seen)
            while queue:
                u,v=queue.popleft()
                for dx,dy in dirs:
                    a,b=u+dx,v+dy
                    if 160<=a<1856 and 96<=b<2048 and (a,b) not in seen and (a,b) not in obs:
                        seen.add((a,b))
                        if (a,b)not in danger:queue.append((a,b))
            other=[]
            for i,v in self.e.items():
                if (v[4] and v[6] and v[3]>0) or hidden or (v[3]>0 and v[6] and self.scene==18):
                    if hidden or any(q in seen for q in self.searchtargets(i,int(not v[4]))):print(describe(v,19),end='\n')
                    else:other.append(i)
            if other:print('other',*other)
        self.send('',view=True,echo=False)
def compress(seq):
    out=[];g=''
    for c in seq:
        if c.startswith('G') and len(g)<3200:g+=c[1:]
        else:
            if g:out.append('G'+g);g=''
            out.append(c)
    if g:out.append('G'+g)
    return '\n'.join(out)
def tokens(s):
    return re.sub('#.*','',s).split()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('cmd',nargs='*')
    ap.add_argument('-r','--route',default='route.txt')
    ap.add_argument('-c','--capture',action='store_true')
    ap.add_argument('-e','--extra',action='store_true')
    ap.add_argument('-m','--min',action='store_true')
    ap.add_argument('-a','--all',action='store_true')
    ap.add_argument('-n','--new',action='store_true')
    ap.add_argument('-w','--write',action='store_true')
    ap.add_argument('-l','--length',type=int,default=76)
    ap.add_argument('-t','--trim',type=int,default=-1)
    ap.add_argument('-b','--back',type=int,default=0)
    ap.add_argument('-f','--folder',default='run')
    a=ap.parse_args()
    route=Path(a.route);cache=route.with_suffix('.json')
    ts=tokens(route.read_text('utf-8-sig')) if route.exists()and not a.new else []
    if a.trim>=0:ts=ts[:a.trim]
    if a.back>0:ts=ts[:-a.back]
    cmd=tokens(' '.join(a.cmd))
    chain=ts+cmd
    q=Quest(a.folder,capture=a.capture)
    records=[]
    if cache.exists() and not a.all:
        for token,row in zip(chain,json.loads(cache.read_text('utf8'))):
            if token!=row[0] or len(records)>=len(ts):break
            records.append(row)
    start=perf_counter();i=0
    def cachewrite():
        if a.write or not cmd and not a.new and not a.back and a.trim<0:
            if a.write:txt(route,'\n'.join(' '.join(x[0]for x in records[j:j+16])for j in range(0,len(records),16))+'\n')
            jsonw(cache,records)
    try:
        if records:
            q.send(compress([m for _,lst,_ in records for m in lst]),echo=False)
            expected=records[-1][2]
            if [q.f,q.scene,q.x,q.y,q.time,q.cash,q.bats]!=expected:
                raise Block('replay mismatch '+str(expected)+' at '+q.head())
        else:q.send('',echo=True)
        for i in range(len(records),len(chain)):
            token=chain[i];begin=len(q.moves);log=q.run(token)
            records.append([token,q.moves[begin:],[q.f,q.scene,q.x,q.y,q.time,q.cash,q.bats]])
            if not a.min or i>=len(ts):
                print(f'{i}:{token} S{q.scene} ({q.x},{q.y})',summarize(log,a.length),flush=True)
        q.info(not a.min,a.extra)
    except Block as er:
        print('STOP',i,chain[i]if i<len(chain)else'',er,summarize(q.log[-20:]),q.log[-6:],flush=True)
        if q.p.poll() is None:q.info(not a.min,a.extra)
        elif str(er)=='通关完成':
            records.append([token,q.moves[begin:],['END']])
    finally:
        q.close();cachewrite()
        print('keys',len(records),'time',round(perf_counter()-start,2))
if __name__=='__main__':main()
