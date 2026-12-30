from sculpt import *
from render import *
import argparse

# One continuous virtual dolly. Target x,y, horizontal offset, camera height and z distance.
path=track([
 (0,-.404,1.012,.362,2.552,7.401),
 (1.529,-.11,1.021,.049,1.53,5.607),
 (2.128,-.344,1.059,-.244,1.611,5.509),
 (2.928,-.654,1.041,-.58,1.702,5.825),
 (3.745,-.82,1.103,-.80,1.32,6.432),
 (4.477,-.886,1.007,-.4,2.27,6.179),
 (5.157,-1.077,.951,.462,3.798,6.07),
 (5.876,-.491,1.03,.93,2.71,6.979),
 (6.55,-.345,1.056,1.148,1.697,7.443),
 (7.441,-.478,1.093,.817,1.202,7.07),
 (8.253,-.803,1.134,.433,1.318,5.898),
 (9.022,-.161,1.038,.052,1.626,6.274),
 (9.665,.441,1.116,-.661,1.43,5.42),
 (10.457,1.036,1.162,-.97,1.614,5.828),
 (10.911,.871,1.25,-.739,1.869,6.392),
 (11.558,.379,1.081,-.177,2.411,6.783),
 (11.949,.249,1.026,.127,1.764,5.826),
 (12.736,.539,1.138,.674,1.177,5.575),
 (13.596,-.201,1.054,.769,1.411,6.823),
 (14.588,-.523,1.003,.141,1.967,6.07),
 (15.532,-.307,1.068,-.36,1.789,6.171),
 (16.197,.389,1.088,-.893,1.741,5.935),
 (16.795,.45,1.105,-.817,1.401,5.201),
 (17.479,1.149,1.027,-.41,1.908,5.914),
 (18.232,1.664,.921,.04,2.876,6.271),
 (18.869,2.331,1.012,.71,3.416,7.892),
 (19.481,2.123,1.33,.785,2.211,7.718),
 (19.817,1.929,1.431,1.017,1.591,7.775),
 (20.361,1.607,1.107,.808,1.149,7.621),
 (21.245,1.531,1.233,.078,1.551,7.243),
 (21.957,1.247,1.167,-.473,2.007,8.195),
 (22.739,1.3,1.089,-.918,1.65,7.533),
 (23.454,1.589,1.323,-.551,1.199,7.096),
 (23.89,1.69,1.459,-.09,1.226,7.515),
 (24.399,1.933,1.146,.642,2.219,7.218),
 (24.995,2.093,.994,1.316,3.613,6.976),
 (25.787,2.382,1.057,.734,2.171,6.218),
 (26.448,2.963,1.288,.105,1.365,5.926),
 (27.17,3.04,1.076,-.319,1.353,5.765),
 (28.321,2.014,1.019,-.717,1.684,5.37),
 (28.997,2.178,1.092,-.882,1.852,5.789),
 (29.739,2.845,1.097,-.698,2.035,6.684),
 (30.847,2.517,1.162,-.279,1.406,6.492),
 (31.86,2.441,1.302,.065,1.023,6.768),
 (32.656,2.287,1.255,.385,1.563,6.461),
 (33.509,1.732,1.156,.921,1.83,7.15),
 (34.557,1.236,1.09,.636,1.493,7.927),
 (35.31,1.383,1.183,.128,1.179,7.701),
 (36.131,1.518,1.059,-.395,1.778,7.31),
 (36.882,2.165,1.241,-.852,1.336,6.974),
 (37.41,2.801,1.59,-.813,1.275,7.472),
 (37.755,3.143,1.237,-.578,1.229,6.417),
 (38.154,3.348,1.023,-.264,1.525,5.663),
 (39.006,2.872,1.085,-.621,2.172,5.798),
 (39.752,2.729,1.039,-1.162,2.899,5.841),
 (40.218,3.081,1.092,-1.283,2.458,5.683),
 (40.881,3.427,1.003,-.85,1.646,6.375),
 (41.606,3.354,.869,-.32,1.346,6.254),
 (43.,3.261,.954,-.639,1.576,5.949)])
def camera(t,mode='track'):
    if mode=='fixed':return V(.49,2.11,10.75),V(.49,1.344,-.02),29.5
    tx,ty,offset,h,z=path(t)
    # Smooth, localized framing changes give the arc headroom before the wrist turns.
    for st,a,b,en,x0,y0,z0 in [
        (5.46,5.93,6.03,6.61,0.,.093,.245),
        (9.23,9.793,10.467,11.19,0.,.181,.624),
        (10.392,10.704,10.854,11.19,0.,.102,.112),
        (11.006,11.36,11.59,11.988,.229,0.,.279),
        (14.4,14.86,15.137,15.519,0.,.131,.397),
        (20.165,20.772,21.06,21.54,.086,.145,.411),
        (21.19,21.618,21.853,22.539,-.195,.035,.27),
        (23.934,24.374,24.827,25.24,-.045,.18,.477),
        (24.409,24.92,25.788,26.414,-.411,.04,.396),
        (25.738,26.258,26.452,27.044,0.,.221,.746),
        (37.005,37.405,37.625,37.962,0.,.105,.426)]:
        w=window(t,st,a,b,en)
        tx+=x0*w;ty+=y0*w;z+=z0*w
    if mode=='top':
        up=window(t,18.184,19.396,19.864,20.432)
        back=window(t,9.613,10.184,10.854,11.457)
        down=window(t,17.365,17.79,18.248,18.586)
        return V(tx+.17,6.93+.3*up,5.676),V(tx,.774+up*.732+back*.249,-.148+down*.19),30.9
    return V(tx+offset,h,z),V(tx,ty,0),29.69
def init(w=1280,h=640,ss=1.25):
    bones=Bones();trees=Batch(bones);cast=Batch(bones)
    forest(trees);man(cast);monster(cast,0);monster(cast,1);keeper(cast)
    return Render(trees,cast,w,h,ss)
def draw(rd,t,mode='track',weight=1.,fx=True):
    b=rd.bones
    p=pose(t)
    blade=rig(b,p)
    a,c=actors(t)
    move_small(b,0,t,a);move_small(b,1,t,c)
    big=boss(t);m=keeper_rig(b,t,big)
    marks=I.copy()
    marks[0,:3]=pt(b['foot-1'],[0,.005,.061])
    marks[1,:3]=pt(b['foot1'],[0,.005,.061])
    marks[2,:3]=a[:3]-Y*.359;marks[3,:3]=c[:3]-Y*.36
    cam=camera(t,mode)
    solid=Batch(b);trans=Batch(b)
    if fx:
        from vines import action
        action(solid,trans,t,blade,p,m,big,cam)
    rd.draw(solid,trans,cam,marks.T,V(big[0],big[6] if t>18.59 else 15.,big[2]),weight)
def picture(rd,t,mode='track',spp=1,fx=True,shutter=.0067):
    rd.start()
    for i in range(spp):
        ts=t+shutter*((i+.5)/spp-.5)
        draw(rd,ts,mode,1./spp,fx)
    return rd.pixels()
def sheet(rd,times,name,cols,mode='track',spp=1,fx=False,size=426):
    h=rd.h*size//rd.w
    card=np.zeros(((h+2)*ceil(len(times)/cols),size*cols),dtype='u1')
    for i,t in enumerate(times):
        img=picture(rd,t,mode,spp,fx)
        img=cv2.resize(img,(size,h),interpolation=cv2.INTER_AREA)
        if cols>1:
            for a,c in [(3,8),(1,252)]:
                cv2.putText(img,'%.3f'%t,(4,15),cv2.FONT_HERSHEY_SIMPLEX,.434,c,a,cv2.LINE_AA)
        j,k=divmod(i,cols)
        card[j*(h+2):j*(h+2)+h,k*size:(k+1)*size]=img
    cv2.imwrite(str(OUT/(name+'.jpg')),card,[cv2.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--mode',default='track')
    ap.add_argument('--ss',type=float,default=1.1)
    ap.add_argument('--width',type=int,default=800)
    ap.add_argument('--size',type=int,default=435)
    ap.add_argument('--spp',type=int,default=1)
    ap.add_argument('--base',action='store_true')
    ap.add_argument('--cols',type=int,default=3)
    ap.add_argument('--name',default='first')
    ap.add_argument('times',type=float,nargs='+')
    args=ap.parse_args()
    renderer=init(args.width,args.width//2,args.ss)
    sheet(renderer,args.times,args.name,args.cols,args.mode,args.spp,not args.base,args.size)
