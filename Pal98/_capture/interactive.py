from quest import *
from assist import nextaid,plan
from contextlib import redirect_stdout
import io
route=Path('route.txt');cache=Path('route.json')
rec=json.loads(cache.read_text('utf8'))
def begin():
    q=Quest()
    q.send(compress([m for _,lst,_ in rec for m in lst]),echo=False)
    if rec and [q.f,q.scene,q.x,q.y,q.time,q.cash,q.bats]!=rec[-1][2]:
        print('mismatch',q.head(),rec[-1]);q.close();raise ValueError('mismatch')
    return q
def save():
    txt(route,'\n'.join(' '.join(row[0]for row in rec[j:j+16])for j in range(0,len(rec),16))+'\n')
    jsonw(cache,rec)
def say(q,kind):
    print(q.head())
    if kind==1:return
    if kind==3:
        print(' '.join(f'{i}{word(i)}×{n}'for i,n in sorted(q.inv.items())))
        print(' '.join(f'{r}:'+' '.join(f'{i}{word(i)}'for i in v[5:]if i)for r,v in q.party.items()))
        return
    with redirect_stdout(io.StringIO())as buf:q.info(True,kind==2)
    for l in buf.getvalue().splitlines()[3:]:
        if l.startswith('other'):print(l[:115]);continue
        i,xy,m,a,p,*details=l.split(' ')
        d=' '.join(details)
        print(f'{i}{m} {xy} {a if a!="#0" else ""} {d}')
def command(q,s):
    global rec
    args=tokens(s);kind=0;detail=45
    if not args:return q
    failed=False
    remaining=deque(args)
    done=set();n=0
    while remaining:
        t=remaining.popleft()
        n+=1
        if n>220:print('batch limit');break
        if t in ('heal','aid','loot','clear','fight','talk'):
            act=plan(q,t,done)
            if not act:continue
            remaining.appendleft(t);t=act
        if t in ('min','all','inv','info'):
            kind=({'min':1,'all':2,'inv':3,'info':0})[t];continue
        if t=='long':detail=600;continue
        if t=='pic':q.send('',view=True);continue
        if t.startswith('group'):
            for j in t[5:].split(':'):show(int(j))
            continue
        if t.startswith('items'):
            print([(i,q.inv.get(i,0),word(i))for i in map(int,t[5:].split(':'))])
            continue
        if t.startswith('undo') or t=='retry':
            if t.startswith('undo'):rec=rec[:-int(t[4:]or 1)]
            q.close();q=begin();continue
        if t.startswith('show'):
            print(rec[-int(t[4:]or 1):]);continue
        if t.startswith('check'):
            print([q.e.get(int(x)) for x in t[5:].split(':')]);continue
        if t.startswith('pc'):
            raw(*map(int,t[2:].split(',')));continue
        if t.startswith('store'):
            r=int(t[5:]);print(' '.join(f'{n}{word(n)}({obj[n][1]})'for n in struct.unpack_from('<9H',data[0],18*r)if n));continue
        beginlen=len(q.moves);old=len(q.log);oldf=q.f;oldscene=q.scene
        try:
            log=q.run(t)
            rec.append([t,q.moves[beginlen:],[q.f,q.scene,q.x,q.y,q.time,q.cash,q.bats]])
            if q.scene!=oldscene:done.clear()
            v=summarize(log,detail)
            if v or q.scene!=oldscene:print(f'{len(rec)-1} {t} S{q.scene}',v)
            elif oldf==q.f and t.startswith('~'):print('skip',t)
        except (Block,BrokenPipeError,OSError,ValueError) as er:
            print('STOP',len(rec),t,str(er),summarize(q.log[old:],110),q.log[-3:],flush=True)
            if str(er)=='通关完成':
                rec.append([t,q.moves[beginlen:],['END']]);save()
                print('END');return None
            failed=True
            break
    save()
    if failed:
        if q.p.poll() is None:
            print('trial',q.head())
        if len(q.moves)==beginlen and q.p.poll() is None:pass
        else:
            q.close();q=begin()
        print('已退到上个动作')
    say(q,kind)
    return q
def loop():
    q=begin();print('READY',len(rec),q.head(),flush=True)
    try:
        while q:
            line=sys.stdin.readline()
            if not line or line.strip()=='bye':break
            try:q=command(q,line)
            except BaseException:
                traceback.print_exc()
                if q:q.close()
                q=begin()
            print('==OK==',flush=True)
    finally:
        if q:q.close()
if __name__=='__main__':loop()
