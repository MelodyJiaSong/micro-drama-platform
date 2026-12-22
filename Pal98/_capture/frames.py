from replay import *
import mmap,bisect
u=c.CDLL(str(here/'unpack.dll'))
class Frames:
    def __init__(self,loc):
        self.loc=Path(loc)
        self.f=(self.loc/'frames.dat').open('rb')
        self.raw=mmap.mmap(self.f.fileno(),0,access=mmap.ACCESS_COPY)
        self.b=c.addressof(c.c_char.from_buffer(self.raw))
        self.img=np.zeros((200,320,4),np.uint8)
        self.status=-1
        self.pt=ptr(self.img)
        self.idx=self.loc/'idx.npy'
        self.nbytes=len(self.raw)
        self.logs=list(logs(loc))
        if self.idx.exists() and self.idx.stat().st_mtime>(self.loc/'frames.dat').stat().st_mtime:self.rows=np.load(self.idx)
        else:
            at=0;rows=[]
            while at<self.nbytes:
                *meta,n=struct.unpack_from('<10I',self.raw,at)
                assert meta[-1]==len(rows) and n>0
                rows.append((*meta,n,at+40))
                at+=40+4*n
            assert at==self.nbytes
            self.rows=np.asarray(rows,dtype='int64');np.save(self.idx,self.rows)
        self.ts=self.rows[:,0].copy();self.n=len(self.rows)
        self.ptrs=self.rows[:,10].tolist(); self.sizes=self.rows[:,9].tolist()
    def close(self):self.raw.close();self.f.close()
    def frame(self,n):
        if n<0:n=0
        if n>=self.n:n=self.n-1
        if n<self.status or n//256>self.status//256:self.status=(n//256)*256-1
        if self.status==n:return self.img
        for j in range(self.status+1,n+1):
            if u.unpack(self.pt,c.c_void_p(self.b+self.ptrs[j]),self.sizes[j])<0:raise RuntimeError(j)
        self.status=n
        return self.img
    def still(self,n):
        return Image.frombytes('RGB',(320,200),self.frame(n).tobytes(),'raw','BGRX')
    def at(self,t):return max(0,bisect.bisect_right(self.ts,t)-1)
    def samples(self,t1,t2,n,name,cols=4):
        s=Image.new('RGB',(cols*320,math.ceil(n/cols)*200))
        for i,t in enumerate(np.linspace(t1,t2,n)):
            s.paste(self.still(self.at(t)),(i%cols*320,i//cols*200))
        s.save(name)
if __name__=='__main__':
    f=Frames(sys.argv[1] if len(sys.argv)>1 else 'trial')
    bt=[v for v in f.logs if v.k=='battle']
    end=[v for v in f.logs if v.k=='back']
    print(f.n,f.ts[-1],len(f.logs),[(x.t,x.a,y.t)for x,y in zip(bt[:8],end[:8])])
    f.samples(bt[0].t,end[0].t,12,'b0.png')
    f.samples(0,56000,12,'open.png')
    f.close()
