"""Read-only SDLPal VFR event frames, including same-tick updates. No writes to upstream folders."""
from build_input import src,repo,home,sha
from pal import g
from pathlib import Path
import ctypes as ct, mmap, struct, bisect, json,sys,csv,subprocess,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
lib=ct.CDLL(str(src/'unpack.dll'))
lib.unpack.argtypes=(ct.c_void_p,ct.c_void_p,ct.c_int)
class Frames:
    def __init__(self,folder):
        self.folder=folder
        self.fp=(folder/'frames.dat').open('rb')
        self.raw=mmap.mmap(self.fp.fileno(),0,access=mmap.ACCESS_COPY)
        rows=[];at=0
        while at<len(self.raw):
            v=struct.unpack_from('<10I',self.raw,at)
            assert v[8]==len(rows) and v[-1]>0
            rows.append((*v,at+40))
            at+=40+4*v[-1]
        assert at==len(self.raw)
        self.rows=rows;self.ts=[j[0] for j in rows];self.pos=-1
        self.n=len(rows); self.ptr=ct.addressof(ct.c_char.from_buffer(self.raw))
        self.buf=np.zeros((200,320,4),np.uint8)
        self.events=[(int(l[0]),l[5],*map(int,l[6:])) for l in csv.reader((folder/'events.tsv').open(encoding='ascii'),delimiter='\t')]
    def frame(self,i):
        if i<0:i+=self.n
        if not 0<=i<self.n:raise IndexError(i)
        if self.pos>i or self.pos//256<i//256:self.pos=(i//256)*256-1
        for j in range(self.pos+1,i+1):
            sz,offset=self.rows[j][-2:]
            if lib.unpack(self.buf.ctypes.data,self.ptr+offset,sz)!=sz:raise ValueError(j)
        self.pos=i
        return self.buf[:,:,:3].copy()
    def at(self,t):return max(0,bisect.bisect_right(self.ts,t)-1)
    def image(self,i):return Image.fromarray(self.frame(i)[:,:,::-1])
    def close(self):self.raw.close();self.fp.close()
    def __enter__(self):return self
    def __exit__(self,*_):self.close()
    def sheet(self,path,ids,cols=4,scale=1,crop=None,title=None):
        if crop is None:crop=(0,0,320,200)
        w,h=map(int,((crop[2]-crop[0])*scale,(crop[3]-crop[1])*scale))
        cols=min(cols,len(ids));pad=5;top=38 if title else 0
        out=Image.new('RGB',((w+pad)*cols+pad,top+math.ceil(len(ids)/cols)*(h+27)+pad),'#111b26')
        draw=ImageDraw.Draw(out)
        font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14)
        if title:draw.text((pad+6,6),title,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',18),fill='#e5be7b')
        for k,b in enumerate(ids):
            i,label=(b,'') if isinstance(b,int) else b
            x=pad+(k%cols)*(w+pad); y=top+pad+(k//cols)*(h+27)
            out.paste(self.image(i).crop(crop).resize((w,h),0),(x,y))
            draw.text((x+2,y+h+1),f'F{i:04d}   {self.ts[i]/1000:.3f}s  {label}',font=font,fill='#d2e7f0')
        path.parent.mkdir(exist_ok=True,parents=True);out.save(path)
    def scan(self):
        sys.path.insert(0,str(g/'fidelity'))
        from scan import detect
        out=detect((t,self.frame(i)) for i,t in enumerate(self.ts))
        out.update(video=(self.folder/'frames.dat').relative_to(repo).as_posix(),sha256=sha(self.folder/'frames.dat'))
        (self.folder/'scan.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),'utf8')
        print(self.folder.name,self.n,'frames',self.ts[0],self.ts[-1],*(str(len(out[x]))+' '+x for x in ['wide','scattered','changes','pulses']))
    def video(self,path,start=0,end=None,fps=50,slow=1):
        if end is None:end=self.events[-1][0]
        assert start>=0 and end>start and not path.exists()
        path.parent.mkdir(parents=True,exist_ok=True)
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-threads','1','-f','rawvideo','-s','320x200','-pixel_format','bgr24','-framerate',str(fps),'-i','-','-an','-vf','scale=960:600:flags=neighbor,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','14','-movflags','+faststart',str(path)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        last=None
        n=math.ceil((end-start)*fps*slow/1000)
        for k in range(n):
            idx=self.at(start+k*1000/(fps*slow))
            if idx!=last:
                b=self.frame(idx).tobytes(); last=idx
            proc.stdin.write(b)
        proc.stdin.close()
        if proc.wait()!=0:raise ValueError(path)
        return n
def folder(k):
    if ':' in k:
        tag,sub=k.split(':')
        if tag=='test':return home/'trials'/sub
        return g/'_internal'/tag/sub
    return home/'takes'/k
if __name__=='__main__':
    k,*opts=sys.argv[1:]
    with Frames(folder(k)) as f:
        for opt in opts:
            if opt=='scan':f.scan()
            elif opt=='video':f.video(f.folder/'reference.mp4')
            elif opt=='events':
                print(' '.join(f'{n}@{t} {e} {a}/{b}/{c}' for t,e,a,b,c,n in f.events if e in ('player','foemagic','foe','result','learn','battle','reset','suspend','stop','back','cast','begin_magic','hp_post','enemy_post','sfx','equip','missing','touch','search')))
            elif opt=='moves':
                print(' '.join(f'{n}@{t} {e} {a}/{b}/{c}' for t,e,a,b,c,n in f.events if e in ('player','foemagic','foe','result','learn','battle','reset','suspend','stop','back','cast','begin_magic','hp_post','enemy_post')))
            elif opt.startswith('sheet'):
                _,ids,*settings=opt.split('=')
                seq=[]
                for token in ids.split(','):
                    if ':' in token:
                        a,b,step=(token+':1').split(':')[:3]
                        seq.extend(range(int(a),int(b) if b else f.n,int(step)))
                    else:seq.append(int(token)%f.n)
                f.sheet(home/'_cache'/f"{k.replace(':','-')}.png",seq,*([int(settings[0])] if settings else []),scale=float(settings[1]) if len(settings)>1 else 1)
