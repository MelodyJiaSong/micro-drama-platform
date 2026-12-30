from studio import *
from lens import *
import sys,os
def draw_frame(rd,t,style,weight=1.,demo=0,enable=True):
    bones=rd.bones
    m=Batch(bones);alpha=Batch(bones);plus=Batch(bones)
    p=pose(t)
    tip=pose_man(m,t,p)
    a,b=creatures(t)
    ma=move_spirit(bones,0,t,a)
    mb=move_spirit(bones,1,t,b)
    cam=camera(t,style)
    shA=a[:3]-Y*.38*a[7];shB=b[:3]-Y*.38*b[7]
    if a[7]<.01:shA[1]=70.
    if b[7]<.01:shB[1]=70.
    v=dict(cam=cam,feet=p.pelvis*V(1,0,1)+Y*max(0.,min(p.leftFoot[1],p.rightFoot[1])),a=shA,b=shB,bootA=pt(bones['foot-1'],[0,.006,.081]),bootB=pt(bones['foot1'],[0,.006,.081]),glow=tip,light=V(0.,0.,0.,.26),burst=0.)
    if enable:
        from atmosphere import effect
        effect(t,m,alpha,plus,p,ma,mb,a,b,v)
    rd.draw(v,m,alpha,plus,t,weight,demo)
def picture(rd,t,style='film',samples=1,demo=0,enable=True,shutter=.008):
    rd.start()
    for i in range(samples):
        sub=(i+.5)/samples-.5
        ts=t+shutter*sub
        if shot(ts)!=shot(t):ts=t
        draw_frame(rd,ts,style,1./samples,demo,enable)
    return rd.pixels()
def review(rd,times,name,cols,style='film',enable=True,samples=1,thumb=None):
    from PIL import ImageDraw, ImageFont
    cw,ch=thumb or (rd.w,rd.h)
    card=Image.new('RGB',(cw*cols,(ch+2)*ceil(len(times)/cols)),'#141725')
    f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',max(13,cw//39))
    st=clock.time()
    for i,t in enumerate(times):
        im=Image.fromarray(picture(rd,t,style,samples,enable=enable))
        if thumb:im=im.resize(thumb,Image.Resampling.LANCZOS)
        if cols>1:
            a=ImageDraw.Draw(im)
            a.text((6,5),f'{t:.3f}',fill='#ffffff',stroke_width=1,stroke_fill='#101122',font=f)
        card.paste(im,((i%cols)*cw,i//cols*(ch+2)))
    path=OUT/(name+'.jpg')
    card.save(path,quality=95,subsampling=0)
    print(name,round(clock.time()-st,2),flush=True)
def arguments():
    ap=argparse.ArgumentParser()
    ap.add_argument('--width',type=int,default=1000)
    ap.add_argument('--ss',type=float,default=1.)
    ap.add_argument('--cols',type=int,default=3)
    ap.add_argument('--spp',type=int,default=1)
    ap.add_argument('--step',type=float,default=0.)
    ap.add_argument('--name',default='test')
    ap.add_argument('--size',type=int,default=0)
    ap.add_argument('--style',default='film')
    ap.add_argument('--base',action='store_true')
    ap.add_argument('times',nargs='+',type=float)
    return ap.parse_args()
if __name__=='__main__':
    args=arguments()
    w=args.width
    rd=init(w,round(w*.45),args.ss)
    frames=np.arange(args.times[0],args.times[1],args.step) if args.step else args.times
    review(rd,frames,args.name,args.cols,args.style,not args.base,args.spp,(args.size,round(args.size*.45)) if args.size else None)

