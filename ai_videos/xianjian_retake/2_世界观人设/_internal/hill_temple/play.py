"""独立 PAL98 取景。只拷贝读取指定存档，命令行中每组方向键停步一次。"""
from pathlib import Path
import json, sys, tempfile, shutil, hashlib, subprocess, re, datetime
from PIL import Image
W = Path(__file__).resolve().parent
D = W.parents[2]
ROOT = D.parents[1]
CAP = ROOT/'Pal98/_capture'
GAME = D/'0_research/game_capture/_internal'
CH = GAME/'_internal/s020_s119/ch23'
DIRS = ((0,1),(-1,0),(0,-1),(1,0))
def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def write(path, x):
    path.parent.mkdir(parents=True,exist_ok=True)
    q=path.with_suffix(path.suffix+'.part')
    q.write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n','utf8')
    q.replace(path)

def read(path):
    return json.loads(Path(path).read_bytes())

def checkpoint(num):
    return CH/f'before{num}.rpg' if str(num).isdigit() else Path(num).resolve()

class Game:
    def __init__(self,slot):
        self.slot=checkpoint(slot)
        self.tmp=tempfile.TemporaryDirectory(dir=W, prefix="palht-")
        self.run=Path(self.tmp.name)
        for x in (CAP/'run').iterdir():
            if x.suffix.lower() in ('.mkf','.msg') or x.name.lower()=='word.dat':
                (self.run/x.name).hardlink_to(x)
        self.proc=None
        self.reset()
    def reset(self):
        self.quit()
        shutil.copyfile(self.slot,self.run/'1.rpg')
        self.proc=subprocess.Popen([CAP/'pal_rec.exe','1','0'],cwd=self.run,
            bufsize=65536,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW)
    def quit(self):
        if self.proc and self.proc.poll() is None:
            self.proc.stdin.write(b'Q\n')
            self.proc.stdin.flush()
            self.proc.wait(timeout=12)
    def __enter__(self):
        return self
    def __exit__(self,*args):
        self.quit()
        self.tmp.cleanup()
    def call(self, cmd, img=None, verbose=False):
        message=('V%d\n'%int(verbose))+cmd+'\n'+('P\n' if img else '')+'?\n'
        q=self.proc
        q.stdin.write(message.encode('ascii'))
        q.stdin.flush()
        log=[]; objs=[]; info=None
        while True:
            line=q.stdout.readline()
            if not line:
                raise RuntimeError((q.poll(),cmd,log[-5:]))
            if line.strip()==b'.':
                break
            if line.startswith(b'@'):
                info=list(map(int,line[1:].split()))
            if line.startswith(b'e'):
                objs.append(list(map(int,line[1:].split())))
            if line.startswith(b'!'):
                log.append(line.decode('ascii').strip())
        if info is None:
            raise RuntimeError(cmd)
        f,m,x,y,dr,ent,ts,cash,mid,music,palette,night,bats=info
        r=dict(seq=cmd,map=m,resource=mid,x=x,y=y,u=(x+2*y)/32,v=(2*y-x)/32,
               facing=dr,ms=ts,frameNo=f,palette=palette,night=night,battles=bats)
        if verbose:
            r.update(events=log,objects=objs)
        if img:
            raw=(self.run/'screen.pal').read_bytes()
            im=Image.frombytes('P',(320,200),raw[1024:])
            im.putpalette(bytes(v for j,v in enumerate(raw[:1024]) if j%4!=3))
            im.convert('RGB').save(img)
            r.update(frame=img.name,sha256=sha(img))
        return r

def play(dest,slot,commands,author='author',raw=False):
    dest.mkdir(parents=True,exist_ok=False)
    keys=['R\nG....']+[str(a) if raw else 'G'+a+'....' for a in commands]
    if not raw:
        assert all(re.fullmatch(r'[0123x]+',a) for a in commands)
    records=[]
    with Game(slot) as game:
        write(dest/'session.json',dict(start=datetime.datetime.now().astimezone().isoformat(),operator=author,
            game=sha(CAP/'pal_rec.exe'),pid=game.proc.pid,checkpoint=sha(game.slot),slot=game.slot.name,commands=keys))
        for j,cmd in enumerate(keys):
            rr=game.call(cmd,dest/f'{j:03}.png',True)
            records.append(rr)
            print(dest.name,j,rr['map'],rr['resource'],rr['u'],rr['v'],rr['night'],rr['ms'],[e for e in rr['events'] if e.startswith(('!battle','!msg','!result','!music'))][:15],flush=True)
    write(dest/'events.json', records)
    write(dest/'walk.json',[{k:v for k,v in r.items() if k not in ('events','objects')} for r in records])
    return records

def inspect_maps():
    sys.path.insert(0,str(CAP))
    from cartography import mapimg,im
    out=W/'game/maps'
    out.mkdir(exist_ok=True,parents=True)
    for res in (1,4,5,19):
        m,pix,fr,alpha,_,_=mapimg(res)
        pix[alpha>0]=fr[alpha>0]
        image=im(pix)
        image.save(out/f'M{res:03}.png')
        image.convert('RGB').resize((1024,1024),Image.Resampling.NEAREST).save(out/f'm{res}.png')
        write(out/f'm{res}.json',dict(resource=res,mapHash=sha(CAP/'run/Map.mkf'),textureHash=sha(CAP/'run/Gop.mkf'),tileMask=sha(CAP/'walk'/f'{res}.npy'),blocked=int(((m&8192)>0).sum())))

if __name__=='__main__':
    k=sys.argv[1]
    if k=='maps':
        inspect_maps()
    elif k=='stock':
        inputs=(CH/'inputs.txt').read_text().splitlines()
        for num in map(int,sys.argv[2:]):
            seq=inputs[inputs.index(f'K{num}')+1:inputs.index(f'K{num+1}')]
            play(W/'game'/f'stock{num}',num,[a for a in seq if a!='S2'],raw=True)
    else:
        play(W/'game'/k,sys.argv[2],sys.argv[3:])
