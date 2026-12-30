from base import *
import numpy as np,cv2
source=(H/'raster.py').read_text('utf-8-sig').split('def replace_frame')[0]
frag=(H/'main.frag').read_text('utf-8-sig').replace('void main(){',(F/'film.glsl').read_text('utf-8-sig')+'\nvoid main(){').replace('float fog=', 'lit=finish(p,v,N,lit,k,shadow,spec,rim,nl,d,f,tm);float fog=').replace('vec3(.253,.492,.551)','vec3(.239,.32,.34)').replace('vec2(960,540)','vec2(1920,1080)').replace('float fog=1.-exp(-max(d-4.,0.)*(k==4?.014:.011)','float fog=1.-exp(-max(d-4.,0.)*(k==4?.058:.019)').replace('vec3 outc=srgb(lit);',r'''
 vec3 outc=srgb(lit);
 float sky=clamp(smoothstep(25.,120.,d)+(k==4?.62:.0),0.,1.);
 vec2 horse=vec2(.5+.33*sin(atan(-v.x,-v.y)*2.),clamp(.235+.77*v.z,.04,.40));
 vec3 hill=texture(canopy,horse).rgb;
 if(k==4)outc=mix(hill,vec3(.60,.685,.69),.54+.3*smoothstep(45.,140.,d));
 else outc=mix(outc,mix(hill,vec3(.60,.685,.69),.58),.67*sky);
 outc=pow(outc,vec3(1.13))*vec3(.974,1.001,.998);
 if((eye.x< -41. || eye.x>41.)&&k!=1 && d>3.){
    vec2 tc=vec2(.5+.44*sin(atan(v.x,v.y)*1.5),clamp(.53+.60*v.z,.01,.99));
    vec3 backdrop=eye.x<0.?texture(woods,tc).rgb:texture(pink,tc).rgb;
    outc=mix(outc,backdrop,smoothstep(4.,17.,d)*.77);
 }
''')
source=source.replace('H=Path(__file__).parent;', 'H=Path(__file__).parent.parent/"lotus_pass125";').replace("(H/'main.frag').read_text()","frag").replace('w,h=960,540','w,h=1920,1080').replace('480,270','960,540').replace('1536,1536','3072,3072').replace('final.clear(.724,.833,.862)','final.clear(.59,.674,.691)').replace('pass1(vao,pr,vp,geo)','')
import types
r=types.ModuleType('r');r.frag=frag;r.__file__=__file__
exec(source,r.__dict__)
pool=read(F/'pool.json')
tex={}
for i,(slot,name) in enumerate(dict(rock='a7c33',water='b2096',canopy='cd7fd',woods='8720a',pink='366ef').items(),3):
 img=cv2.imdecode(np.fromfile(pool[name],np.uint8),cv2.IMREAD_COLOR)
 tex[slot]=r.ctx.texture((img.shape[1],img.shape[0]),3,img[:,:,::-1].copy().tobytes());tex[slot].build_mipmaps();tex[slot].use(i);r.pr[slot]=i
roots=np.arange(len(r.names))
for _ in range(22):roots=np.where(r.parent[roots]>=0,r.parent[roots],roots)
skip=('少年','还刀','锤头','锤柄','飞沫','回波','锤首','木屑','铜箍','五符','莲子','残甲','武士','落叶痕','旧日客栈','白柱','裂柄','崩石','碎甲','碎片','虬枝','冠.','灌木','桃枝','冠','桃花','脉.','支脉','露.','滴水','阵纹','卦','机关','菱花','方章','桥纹','铜线','阳刻')
mask=np.array([not r.names[x].startswith(skip) and not r.names[j].startswith(skip) for j,x in enumerate(roots)])
r.film &=mask;r.dry &=mask
out=F/'angles';out.mkdir(exist_ok=True)
cams=read(P/'_internal/calibration.json')['shots']
views={}
def draw(j,row,f):
 r.samples[f].update({k:row[k] for k in ('eye','target','lens')})
 data=r.draw(f)[:,:r.w]
 data=cv2.resize(data,(1280,720),interpolation=cv2.INTER_AREA)
 file=out/(j+'.png')
 assert cv2.imwrite(str(file),data,[cv2.IMWRITE_PNG_COMPRESSION,2])
 views[j]=str(file)
for c in cams:
 draw(c['camera'],c,c['view']['fr'])
 if len(views)%10==0:print(len(views),flush=True)
draw('wide',dict(eye=[-68,-72,71],target=[0,9,0],lens=22),cams[4]['view']['fr'])
sheet([(k[4:],v)for k,v in views.items()],'render',8,168)
dump(F/'angles.json',views)
