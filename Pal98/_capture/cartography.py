from paldata import *
from concurrent.futures import ThreadPoolExecutor
ma=mkf('map')
go=mkf('gop')
def mapimg(k):
    a=yj(ma[k]);b=go[k];assert len(a)==65536
    pix=np.zeros((2048,2048),np.uint8)
    fr=np.zeros_like(pix);alpha=np.zeros_like(pix)
    n=codec.drawmap(a,b,len(b),ptr(pix),None,2048,2048,0,0,0)
    n2=codec.drawmap(a,b,len(b),ptr(fr),ptr(alpha),2048,2048,0,0,1)
    return np.frombuffer(a,'<u4').reshape(128,64,2),pix,fr,alpha,n,n2
def render(k):
    m,pix,fr,alpha,n,n2=mapimg(k)
    name=f'M{k:03}'
    np.save(here/'walk'/f'{k}.npy',m)
    walk=(m & 0x2000)==0
    y,x,h=np.where(walk)
    if len(x):
        x=x*32+h*16;y=y*16+h*8
        box=[max(0,min(x)-160),max(0,min(y)-120),min(2048,max(x)+160),min(2048,max(y)+110)]
    else:box=[0,0,2048,2048]
    box=list(map(int,box))
    base=im(pix)
    sf=im(fr,alpha=alpha)
    if alpha.any():
        base.save(A/'地图分层'/f'{name}_底层.png',compress_level=4)
        sf.save(A/'地图分层'/f'{name}_前景.png',compress_level=4)
    pix[alpha>0]=fr[alpha>0]
    globe=im(pix)
    globe.save(A/'无人物全图'/f'{name}.png',compress_level=4)
    im(pix,nt=True).save(A/'夜色调色板预览'/f'{name}.png',compress_level=4)
    thumb=globe.crop(box).convert('RGB')
    thumb.thumbnail((512,448),Image.Resampling.LANCZOS)
    thumb.save(pre/'maps'/f'{name}.webp',quality=88,method=2)
    return [name,','.join(str(i)for i,s in enumerate(scenes)if s[0]==k),*box,int(walk.sum()),int(alpha.any()),n,n2]
def maps():
    for p in [here/'walk',pre/'maps',A/'地图分层',A/'无人物全图',A/'夜色调色板预览']:mkdir(p)
    with ThreadPoolExecutor(6) as ex:
        out=[]
        for r in ex.map(render,[k for k,d in enumerate(ma)if d]):
            if len(out)%20==0 or any(r[-2:]):print(r,flush=True)
            out.append(r)
    table(A/'地图索引.csv','地图编号 场景编号 可达参考左 可达参考上 可达参考右 可达参考下 通行格数 有前景 底层警告 前景警告',out)
    jsonw(here/'maps.json',out)
def sheet(nums,file,cols=5,w=240,h=195):
    s=Image.new('RGB',(w*cols,(h+22)*math.ceil(len(nums)/cols)),(27,32,38));dr=ImageDraw.Draw(s)
    for i,k in enumerate(nums):
        x=i%cols*w;y=i//cols*(h+22)
        z=Image.open(pre/'maps'/f'M{k:03}.webp')
        z.thumbnail((w-5,h-4))
        s.paste(z,(x+(w-z.width)//2,y+(h-z.height)//2))
        dr.text((x+5,y+h),f'M{k:03}  S'+','.join(str(i)for i,t in enumerate(scenes)if t[0]==k),(245,224,180),font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',15))
    s.save(file,quality=93)
if __name__=='__main__':
    maps()
    nums=[i for i,t in enumerate(ma) if t]
    for j in range(0,len(nums),30):sheet(nums[j:j+30],here/f'maps{j//30}.jpg')
