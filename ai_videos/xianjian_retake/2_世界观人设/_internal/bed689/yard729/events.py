from replay import *
import tempfile, subprocess as sp,shutil,struct
p=walk.p
def mkf(path):
    d=path.read_bytes()
    off=struct.unpack_from('<%dI'%(struct.unpack_from('<I',d)[0]//4),d)
    return [d[s:t]for s,t in zip(off,off[1:])]
sss=mkf(p/'run/sss.mkf')
scenes=[(0,0,0,0),*struct.iter_unpack('<4H',sss[1])]
ev=[(0,)*16,*struct.iter_unpack('<hHHhHHh9H',sss[0])]
def eventlist(rows):
    a=[]
    for i in rows:
        x,y=i[1:3];u,v=(x+2*y)/32,(2*y-x)/32
        if 81<=u<=108 and 13<=v<=39: a.append([i[0],u,v,ev[i[0]][8],*i[3:]])
    return a
out={}
with tempfile.TemporaryDirectory(dir=root) as tmp:
    tmp=Path(tmp)
    for f in (p/'run').iterdir():
        if f.suffix.lower() in ('.mkf','.msg') or f.name.lower()=='word.dat':(tmp/f.name).hardlink_to(f)
    shutil.copyfile(save,tmp/'1.rpg')
    with sp.Popen([p/'pal_rec.exe','1','0'],cwd=tmp,bufsize=0,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL)as q:
        try:
            for n,cmd in [('outside','R\nG....'),('hall','G22....'),('again','G000....'),('house','G0000000000....\nG111111....\nG1....')]:
                q.stdin.write(('V0\n'+cmd+'\n?\n').encode());q.stdin.flush()
                rows=[];state=None
                while 1:
                    line=q.stdout.readline()
                    if not line:raise RuntimeError('recorder closed')
                    if line.startswith(b'@'):state=list(map(int,line[1:].split()))
                    elif state and line.startswith(b'e'):rows.append(list(map(int,line[1:].split())))
                    elif line.strip()==b'.':break
                k=state[1];m=state[8]
                out[n]={'scene':k,'map':m,'xy':state[2:4],'header':state}
                if n=='outside':out[n]['events_id_u_v_staticSprite_state_mode_liveSprite_trigger_auto_vanish_direction']=eventlist(rows)
                print(n,k,m,scenes[k][:1],state[2:4],len(rows))
        finally:
            if q.poll() is None:q.stdin.write(b'Q\n');q.stdin.flush()
print(out['outside']['events_id_u_v_staticSprite_state_mode_liveSprite_trigger_auto_vanish_direction'][:22])
m=out['outside']['map']
f=p/'walk'/f'{m}.npy'
if f.exists():
    import numpy as np
    mat=np.load(f);blocked=[]
    for u in range(81,109):
        for v in range(14,40):
            if mat[(u+v)//2,(u-v)//2,(u+v)%2]&8192:blocked.append([u,v])
    out['static']={'sha256':sha(f),'blocked':blocked}
    print('static',[(u,v)for u,v in blocked if 90<=u<=106 and 20<=v<=33])
(root/'events.json').write_text(json.dumps(out,indent=1),'utf8')


