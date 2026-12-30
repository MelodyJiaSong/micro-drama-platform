"""另走岔路与完整故事触发，保留回传 PNG、按键和时钟。原始帧流只读解包，不制作视频。"""
from explore import *
import math, bisect, os
def double_walk():
    for card,points in [
        ('hill',[(18,4),(40,-4),(75,-16),(94,-21),(111,1),(149,16),(164,37),(160,58),(175,63),(156,60),(146,89),(120,92),(115,71),(90,50),(73,34),(64,47),(55,30),(43,16),(19,3)]),
        ('temple',[(90,12),(77,12),(66,15),(58,10),(51,-10),(61,-16),(77,-5),(85,4),(91,16),(63,24),(62,34),(64,43),(94,45),(110,66),(136,86),(132,41),(105,32),(93,42),(64,42),(65,26),(80,15),(76,11)]),
        ('shrine_hall',[(48,1),(48,-3),(53,0),(54,6),(51,15),(46,17),(38,17),(41,9),(38,4),(44,4),(47,2),(40,0),(39,-4),(53,-3),(55,15),(47,18)])]:
        q=read(W/'game/sweep'/card/'grid.json')
        seen=set(map(tuple,q['seen']))
        marks=[min(seen,key=lambda p:(math.dist(p,x),p)) for x in points]
        for j in range(2):
            name='loop_'+card+str(j+1)
            if (W/'game'/name/'walk.json').exists():continue
            pts=marks if not j else ([marks[len(marks)//2]]+list(reversed(marks)))
            result=tour(card,name,pts)
            assert result[1:]==pts,(result,pts)
def story(num, name, commands):
    dest=W/'game'/name
    if (dest/'sequence.json').exists():return
    dest.mkdir(exist_ok=True,parents=True)
    with Game(num) as game:
        game.quit()
        args=[CAP/'pal_rec.exe','1','1']
        keys=['R','G....',*commands,'?','Q']
        (dest/'keys.txt').write_text('\n'.join(keys)+'\n','ascii')
        rec=subprocess.run(args,cwd=game.run,input=(dest/'keys.txt').read_bytes(),capture_output=True,check=True,timeout=300,creationflags=subprocess.CREATE_NO_WINDOW)
        (dest/'engine.txt').write_bytes(rec.stdout)
        shutil.copyfile(game.run/'events.tsv',dest/'events.tsv')
        stream=game.run/'frames.dat'
        sys.path.insert(0,str(CAP))
        original=Path.cwd()
        from frames import Frames
        os.chdir(original)
        f=Frames(game.run)
        print(name, f.n, f.rows[0], f.rows[-1], flush=True)
        chosen={0,f.n-1}
        for j in range(f.n):
            if not j or f.ts[j]//(300 if num==334 else 1300)!=f.ts[j-1]//(300 if num==334 else 1300):chosen.add(j)
        for item in f.logs:
            if item.k in ('msg','battle','result','back','music','box','choice','trigger','sfx'):
                x=f.at(item.t)
                if item.k=='trigger' and item.a>35000:continue
                chosen.update([max(x-1,0),x,min(f.n-1,x+2)])
        seq=[]
        for x in sorted(chosen):
            img=dest/f'{x:05}.png'
            f.still(x).save(img)
            seq.append(dict(frame=x,timeMs=int(f.ts[x]),state=f.rows[x,1:8].tolist(),sha256=sha(img)))
        write(dest/'sequence.json',dict(slot=num,saved=sha(game.slot),inputs=sha(dest/'keys.txt'),events=sha(dest/'events.tsv'),game=sha(CAP/'pal_rec.exe'),rawCount=f.n,frames=seq))
        f.close()
def replay():
    full=(CH/'inputs.txt').read_text().splitlines()
    def extract(i,j):
        return [s for s in full[full.index('K'+str(i)):full.index('K'+str(j))] if not s.startswith(('S','K'))]
    for num,name,steps in [(334,'lesson_a',extract(334,335)),(334,'lesson_b',['G311....','G222222....','G332....','G111....','G322222222222....','G....']),
                           (335,'dawn_a',extract(335,337)),(336,'dawn_b',['G0....','G33333333....','G033333....','G233333333333333....']),
                           (312,'night_a',extract(312,334)),(337,'return_a',extract(337,338))]:
        story(num,name,steps)
def overview(folder,start=0,stop=10**6,count=16):
    out=W/'game'/folder
    if (out/'sequence.json').exists():
        frames=[out/f"{k['frame']:05}.png" for k in read(out/'sequence.json')['frames'] if start<=k['timeMs']<=stop]
    else:
        frames=sorted(out.glob('*.png'))
    from PIL import ImageDraw
    chosen=[frames[j]for j in sorted({int(i) for i in np.linspace(0,len(frames)-1,min(count,len(frames)))})]
    proof=Image.new('RGB',(1280,math.ceil(len(chosen)/4)*220),'#121719')
    draw=ImageDraw.Draw(proof)
    for i,x in enumerate(chosen):
        ox,oy=i%4*320,i//4*220
        proof.paste(Image.open(x),(ox,oy));draw.text((ox+4,oy+201),x.name,fill='#fafafa')
    proof.save(W/'game'/(folder+f'_{start}.png'))
if __name__=='__main__':
    double_walk()
    replay()
    for name in ('lesson_a','lesson_b','dawn_a','dawn_b','night_a','return_a',*['loop_'+k+str(j) for k in SEEDS for j in (1,2)]):
        overview(name)
