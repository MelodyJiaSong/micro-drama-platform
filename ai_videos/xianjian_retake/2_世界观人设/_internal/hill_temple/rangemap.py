"""将已开档实测的落脚位置、工程地标、机位投影在同一等比坐标图。"""
from dossier import *
import math,functools
from datetime import datetime

PAPER='#101e20';INK='#eee7d1';TEA='#bbd2c4';OCHRE='#ffca74';CYAN='#87d2ed';DARK='#162629';ROSE='#f09b80'
S=2
@functools.lru_cache(maxsize=48)
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc'if bold else'msyh.ttc'),size*S)
def project(k):
    folder=stage(k);proj=master(k)
    raw=folder/(k+'_landings.json')
    table=folder/'clearance'/(k+'.json')
    hold=load(table)
    assert hold['project']==sha(proj)
    key=load(layout(k))[k];views=key['views'];marks=key['anchors']
    if k=='hill':
        landmarks=['镇口','分岔','高草坳','过山脊','路牌','路边露草','龙涎草','止血草','岔口老树']
        spacing=10;title='镇口至庙口';subtitle='上下支路与沿途地标'
    elif k=='temple':
        landmarks=['下山口','外门线','瓦脊','石井','东山墙破口','井后松','枯木','矮几','下层盘道']
        spacing=10;title='庙坪及山道';subtitle='门外、井边、屋后与下层回环'
    else:
        landmarks=['内门线','西三格窗','香炉','倒匾','断栅','供桌','神龛','陶缸','东墙草堆']
        spacing=1;title='山神庙正殿';subtitle='入口、中轴、两侧及后龛'
    floor=load(raw)
    coords={name:d['xyz']for name,d in hold['stations'].items()}
    anchors={a:marks[a][1:]for a in landmarks}
    cxyz=[r[2:5] for r in floor]+list(coords.values())+list(anchors.values())+[v['eye']for v in views.values()]
    if k!='hill':cxyz+=[[-5.65,0,0],[5.65,11.54,0]]
    x,y,z=np.asarray(cxyz).T;mins=[x.min(),y.min()];maxs=[x.max(),y.max()]
    lo,hi=np.min([r[4]for r in floor]),np.max([r[4]for r in floor])
    W,H=2000,1250
    image=Image.new('RGB',(W*S,H*S),PAPER)
    g=ImageDraw.Draw(image)
    def pt(p):return tuple(round(a*S)for a in p[:2])
    def text(x,y,msg,color=INK,size=20,bold=False,align='lm'):g.text(pt((x,y)),msg,fill=color,font=font(size,bold),anchor=align)
    def line(pts,color,width=1):g.line([pt(p)for p in pts],color,round(width*S),joint='curve')
    def rect(box,col,edge=None):g.rectangle([v*S for v in box],col,outline=edge,width=S)
    def circ(x,y,r,c,edge=None):g.ellipse(pt((x-r,y-r))+pt((x+r,y+r)),c,outline=edge,width=2*S)
    sc=min(1190/(maxs[0]-mins[0]),890/(maxs[1]-mins[1]))
    mx,my=(np.asarray(mins)+np.asarray(maxs))/2
    def loc(a):return (697+(a[0]-mx)*sc,628-(a[1]-my)*sc)
    text(53,59,TITLES[k],INK,36,True)
    text(400,61,subtitle,TEA,23)
    text(1361,60,'场地实测   /   '+SITES[k].upper()+'     '+stage(k).name.upper(),OCHRE,19,True,'rm')
    line([(52,108),(1950,108)],'#42544e',2)
    text(1414,61,'实测位置与机位',INK,31,True)
    text(1940,62,'单位   m',TEA,20,False,'rm')
    rect((53,135,1358,1120),'#142427','#314843')
    for j in range(-30,31):
        xx,yy=loc((spacing*j,spacing*j))
        if 73<xx<1335:
            line([(xx,136),(xx,1119)],'#4d605a' if j==0 else '#223838')
            text(xx,1140,('%+d'%(spacing*j))if j else'0',TEA,16,False,'mm')
        if 159<yy<1095:
            line([(54,yy),(1357,yy)],'#4d605a' if j==0 else '#223838')
            text(46,yy,('%+d'%(spacing*j))if j else'0',TEA,15,False,'rm')
    def color(z):
        frac=(z-lo)/max(hi-lo,.00001) if hi-lo>.08 else .58
        return tuple(np.rint((1-frac)*np.array([48,87,96])+frac*np.array([148,165,119])).astype(int))
    for u,v,x,y,z,face in floor:
        box=[loc(xy(k,u+a,v+b))for a,b in [(-.505,-.505),(.505,-.505),(.505,.505),(-.505,.505)]]
        g.polygon([pt(p)for p in box],color(z))
    if k!='hill':
        line([loc(p)for p in [(-.94,0),(-5.65,0),(-5.65,11.54),(5.65,11.54),(5.65,0),(.94,0)]],TEA,4)
        line([loc(p)for p in [(-.94,0),(.94,0)]],ROSE,4)
    line([(101,222),(101,169)],INK,2)
    g.polygon([pt(p)for p in [(101,159),(91,182),(101,178),(111,182)]],INK)
    text(122,178,'+Y',INK,19,True)
    text(122,205,'工程轴',TEA,16)
    bar=spacing*2 if k=='hill' else spacing
    length=bar*sc
    text(1324,1080,f'{bar:g} m',INK,17,True,'rb')
    line([(1324-length,1080),(1324-length,1095),(1324,1095),(1324,1080)],INK,3)
    labels=[]
    for n,(name,v)in enumerate(views.items()):
        cx,cy=loc(v['eye']);tx,ty=loc(v['target'])
        ang=math.atan2(ty-cy,tx-cx);distance=math.hypot(ty-cy,tx-cx)
        if distance>1:
            r=min(distance,max(52,min(sc*2.8,112)));ex,ey=cx+r*math.cos(ang),cy+r*math.sin(ang)
            line([(cx,cy),(ex,ey)],ROSE,2)
            line([(ex-12*math.cos(ang+d),ey-12*math.sin(ang+d))for d in [.55,0,-.55]],ROSE,2)
            g.polygon([pt(p)for p in [(ex,ey)]+[(ex-11*math.cos(ang+d),ey-11*math.sin(ang+d))for d in [.5,-.5]]],ROSE)
        labels.append((cx,cy,chr(65+n),ROSE))
    for idx,a in enumerate(anchors.values()):labels.append((*loc(a),str(idx+1),OCHRE))
    for idx,a in enumerate(coords.values()):labels.append((*loc(a),str(idx+11),CYAN))
    occupied=[];dots=[(x,y)for x,y,_,_ in labels]
    for x,y,msg,c in labels:
        def options():
            for radius in range(25,225,6):
                for j in range(20):
                    ang=math.pi*(j/10-.23)
                    a=x+radius*math.cos(ang);b=y+radius*math.sin(ang)
                    if not(74<=a<=1335 and 156<=b<=1098)or (a<197 and b<253)or (a>1300-length and b>1030):continue
                    if all(math.hypot(a-u,b-v)>36 for u,v,*_ in occupied)and all(math.hypot(a-u,b-v)>21 for u,v in dots):yield a,b
        a,b=next(options())
        occupied.append((a,b,msg,c))
        line([(x,y),(a,b)],c,1.5)
        circ(x,y,4,c)
    for x,y,msg,c in occupied:
        circ(x,y,15,DARK,c);text(x,y-1,msg,c,16,True,'mm')
    def info(y,col,label,note):
        text(1415,y,label,col,23,True)
        text(1940,y,note,TEA,17,False,'rm')
    def row(y,ident,c,title,nums):
        text(1416,y,ident,c,18,True)
        text(1464,y,title,INK,18)
        for j,x in enumerate(nums):text(1732+104*j,y,'% .2f'%x,TEA,18,False,'rm')
    info(152,OCHRE,'固定地标','X              Y              Z')
    for n,(a,xyz)in enumerate(anchors.items()):row(191+n*31,str(n+1),OCHRE,a,xyz)
    line([(1415,470),(1940,470)],'#42544e')
    info(496,CYAN,'静态量测站位','1.78 m 等身标尺')
    for n,(a,xyz)in enumerate(coords.items()):row(535+n*31,str(n+11),CYAN,a,xyz)
    line([(1415,846),(1940,846)],'#42544e')
    info(875,ROSE,'摄影机中心','焦距 mm  /  正交宽 m')
    for n,(name,v)in enumerate(views.items()):
        suffix='%.1f'%v['lens'] if not v['span']else'宽 %.1f'%v['span']
        row(914+n*33,chr(65+n),ROSE,ANG[name]+'  '+suffix,v['eye'])
    text(1416,1111,'局部坐标系  /  X 向右，Y 向上，Z 为标高。',TEA,18)
    line([(52,1162),(1950,1162)],'#42544e',2)
    text(53,1201,f'可落脚点   {len(floor):,}      标高   {lo:.3f} 至 {hi:.3f} m     方格   {spacing} m',INK,20)
    text(752,1201,'地面由低到高'if hi-lo>.08 else '同一地坪',TEA,18)
    for i in range(130):rect((900+i,1193,901+i,1210),color(lo+(hi-lo)*i/129))
    text(1940,1201,('门线宽 1.88 m     ' if k!='hill'else'')+'工程  SHA-256   '+hold['project'][:16],TEA,18,False,'rm')
    out=folder/'clearance'/(k+'_map.png')
    image.resize((W,H),Image.Resampling.LANCZOS).save(out)
    dump(out.with_suffix('.json'),dict(project=hold['project'],inputs=[proof(f)for f in (layout(k),raw,table,Path(__file__))],figure=proof(out),
        anchors=list(anchors),points=len(floor),metersPerPixel=1/sc,grid=spacing,at=datetime.now().astimezone().isoformat()))
    print(k,len(floor),lo,hi,sc,flush=True)
if __name__=='__main__':
    for k in sys.argv[1:] or TITLES:project(k)

