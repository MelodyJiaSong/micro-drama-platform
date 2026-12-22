import sys, math, time, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from math import sin,cos,pi
import numpy as np
import moderngl as gl
from PIL import Image
ROOT=Path(__file__).resolve().parent
repo=ROOT.parents[1]
work=ROOT/'_internal'
def smooth(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)))
    return x*x*(3-2*x)
def makefish(x,y,z,size,ang,yaw,bank,idx):
    c,s=cos(ang),sin(ang)
    a,b=cos(yaw),sin(yaw)
    r,k=cos(bank),sin(bank)
    return [x,y,z,size,c*a,s*a,b,0,-s*r-c*b*k,c*r-s*b*k,a*k,idx]
def anim(t):
    S=lambda a,b:smooth(a,b,t)
    rear=S(0,5.4)
    chase=S(5,10)
    out=1-math.exp(-max(0,t-10)*.9)
    swim=S(14.2,20.5)
    sx=.56-.41*chase-.15*out
    sy=.091+.015*cos(t*.74)
    size=.945-.555*rear+.085*chase-.38*out+.42*sin(swim*pi)
    px=.69-.30*rear-.24*chase-.55*out+3.01*swim
    py=.045+.12*sin(t*1.21)*(1-chase)+.05*chase-.06*out+.19*sin(swim*pi*2)
    ang=.065+.14*sin(t*1.21+.37)*(1-.56*chase)+.16*sin(swim*2*pi+.9)*out
    yaw=-.25+.64*sin(t*.82)*(.45+.55*rear)+.49*out-.24*sin(swim*pi)
    bank=.23*sin(.86*t)+.11
    z=.52*cos(t*.74)*(1-chase)+.86*sin(swim*pi)
    f=1-.28*z
    fish=makefish(px*f,py*f,z,size,ang,yaw,bank,0.)
    point=(px+-.009+.27*(1-chase)+.147*S(6.1,8.45)*(1-S(8.45,9.97)),py-.026+ .091*cos(t*2.3)*(1-chase))
    return (sx,sy,.58-.23*rear+.063*chase-.152*out),point,fish
def school(t,sun):
    fish=[]
    for i in range(235):
        j=i%3
        f=i*.6180339887%1
        w=i*.314159265%1
        t0=t-10.04-.19*j-1.28*f
        if t0<=0:continue
        q=1-math.exp(-.72*t0)
        a=2*pi*j/3+f*4.38+t0*(.41+.16*w)+.17*sin(i*389.1+t*.6)
        r=q*(.215+f*.77+.068*sin(i*872.32+t))
        lean=.19*cos(t*.32+j*.35)
        x,y=cos(a)*r,sin(a)*r*(.337+sin(i*69.44)*.059)
        X=x*cos(lean)-y*sin(lean)
        Y=y*cos(lean)+x*sin(lean)
        z=.68*sin(a)*q-.52+.37*sin(i*3.21)
        size=(.009+.013*w+.018*f**3+.013*(i%17==0))*q
        theta=math.atan2(.337*cos(a),-sin(a))+lean-.23*(1-q)
        fish.append(makefish(X+sun[0],Y+sun[1],z,size,theta,.62*cos(a),.5*sin(i+t),i+1))
    return sorted(fish,key=lambda f:f[2])
def mesh(parts,level):
    vertices=[];indices=[];start=0
    for i in parts:
        if level: a,b=[(185,212),(38,36),(38,36),(84,156),(55,92),(53,85),(53,85),(35,55),(35,55),(24,8),(24,8)][i]
        else:a,b=(23,16) if not i else (10,14)
        x,y=np.mgrid[:a+1,:b+1]
        vertices.append(np.array([x/a,y/b,x*0+i]).reshape(3,-1).T)
        k=(x*(b+1)+y)[:-1,:-1].ravel()+start
        indices.append(np.array([k,k+1,k+b+1,k+1,k+b+2,k+b+1]).T)
        start+=x.size
    return np.vstack(vertices).astype('f4'),np.vstack(indices).astype('i4')
def file(name):return (ROOT/name).read_text('utf8')
class Film:
    def __init__(self,w,h):
        c=self.ctx=gl.create_standalone_context(require=430)
        print(c.info['GL_RENDERER'],w,h,flush=True)
        self.w,self.h=w,h
        common='#version 430\n'+file('common.glsl')+'\n'
        vert='out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,.999,1.);}'
        def prog(v,f):
            p=c.program(vertex_shader=common+v,fragment_shader=common+f)
            for k,val in [('res',(w,h)),('aspect',w/h),('tex',0),('raw',1)]:
                if k in p:p[k].value=val
            return p
        self.sky=prog(vert,file('sky.frag'))
        self.post=prog(vert,file('post.frag'))
        self.fish=prog(file('koi.vert'),file('koi.frag'))
        self.dust=prog(file('dust.vert'),'in vec4 tint;out vec4 color;void main(){vec2 p=gl_PointCoord-.5;color=tint*exp(-dot(p,p)*18.);}')
        rng=np.random.default_rng(316)
        self.noise=c.texture((512,512),1,rng.integers(0,256,512**2,dtype='u1').tobytes())
        self.noise.use(0)
        self.ds=c.vertex_array(self.dust,[(c.buffer(rng.random((31700,4),dtype='f4')),'4f','seed')])
        self.cards=[c.vertex_array(p,[]) for p in (self.sky,self.post)]
        self.objects=c.buffer(reserve=48*256)
        def build(parts,l=1):
            v,i=mesh(parts,l)
            return c.vertex_array(self.fish,[(c.buffer(v.tobytes()),'3f','param'),(self.objects,'4f 4f 4f /i','center','axis','up')],c.buffer(i.tobytes()))
        self.school=build([0,3,4,5,6],0)
        self.body=build([0,1,2,9,10])
        self.fins=build([6,8,4,3,7,5])
        self.raw=c.texture((w,h),4,dtype='f2')
        self.raw.repeat_x=self.raw.repeat_y=False
        self.target=c.framebuffer(self.raw,c.depth_renderbuffer((w,h)))
        self.final=c.simple_framebuffer((w,h),components=4)
    def frame(self,t):
        c=self.ctx
        sun,point,fish=anim(t)
        for p in (self.sky,self.post,self.fish,self.dust):
            for k,v in [('T',t),('sun',sun),('spark',point)]:
                if k in p:p[k].value=v
        self.target.use()
        self.target.clear()
        c.enable_only(0)
        self.cards[0].render(vertices=3)
        c.enable_only(gl.DEPTH_TEST|gl.BLEND)
        c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        crowd=school(t,sun)
        if crowd:
            self.objects.write(np.array(crowd,'f4'))
            self.school.render(instances=len(crowd))
        self.objects.write(np.array(fish,'f4'))
        self.body.render()
        self.fins.render()
        c.enable(gl.PROGRAM_POINT_SIZE)
        c.blend_func=gl.ONE,gl.ONE
        self.ds.render(mode=gl.POINTS)
        c.enable_only(0)
        self.raw.build_mipmaps(0,7)
        self.raw.use(1)
        self.final.use()
        self.cards[1].render(vertices=3)
        return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def gate():
    sys.path.insert(0,str(repo))
    from tools.production_checklist import VideoSubmissionGate
    VideoSubmissionGate.require(ROOT)
def render(width,height,rate,samples):
    gate()
    film=Film(width*3//2,height*3//2) if samples>1 else Film(width,height)
    tag=hashlib.sha256(b''.join(x.read_bytes() for x in sorted(ROOT.glob('*')) if x.suffix in {'.py','.glsl','.vert','.frag'})).hexdigest()[:12]
    dest=work/f'frames_{width}_{rate}_{samples}_{tag}'
    dest.mkdir(exist_ok=True)
    start=time.time()
    def save(frames,path):
        im=frames[0] if len(frames)==1 else Image.blend(*frames,.5).resize((width,height),Image.Resampling.LANCZOS)
        tmp=path.with_suffix('.tmp')
        im.save(tmp,format='PNG',compress_level=1)
        tmp.replace(path)
    pending=[]
    pool=ThreadPoolExecutor(4)
    for i in range(rate*22):
        path=dest/f'{i:05}.png'
        if path.exists():continue
        frames=[film.frame((i+.62*(j+.5)/samples)/rate) for j in range(samples)]
        pending.append(pool.submit(save,frames,path))
        if len(pending)>7:pending.pop(0).result()
        if i%24==0:print(i,round(time.time()-start,1),flush=True)
    for job in pending:job.result()
    pool.shutdown()
    out=ROOT/'Eclipse.mp4' if rate==24 else work/'preview.mp4'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate',str(rate),'-i',str(dest/'%05d.png'),'-an','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','14','-preset','fast','-movflags','+faststart',str(out)],check=True)
if __name__=='__main__':
    if sys.argv[1:2]==['final']:render(1920,816,24,2)
    elif sys.argv[1:2]==['preview']:render(800,340,12,1)
    else:
        f=Film(1200,510)
        for t in sys.argv[1:] or ['0','4','8','10','12','16','20']:
            f.frame(float(t)).save(work/f't{t}.png')


