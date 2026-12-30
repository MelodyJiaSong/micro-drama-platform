"""Build an isolated, reproducible 2-shot review. The m11 mesh and both reference rigs are read-only."""
from grounds import *
import re
C6='Assets/C6/';EDIT='Assets/Editor/';PROD='Assets/Production/';MAT='Assets/Resources/'
sources={};generated={}
def edit(rel,changes=(),source=None):
 src=Path(source) if source else ORIGINAL/rel
 dest=KIT/rel
 sources[src.as_posix()]=sha(src)
 text=src.read_text(encoding='utf-8-sig')
 for old,new in changes:
  assert text.count(old)==1,(rel,old)
  text=text.replace(old,new)
 if not dest.exists() or dest.read_text(encoding='utf-8-sig')!=text:
  dest.parent.mkdir(exist_ok=True,parents=True);dest.write_text(text,encoding='utf-8',newline='\n')
 generated[rel]=sha(dest)
def assemble():
 RENDERS.mkdir(exist_ok=True)
 if not KIT.exists():
  for folder in ['Assets','Packages','ProjectSettings']:shutil.copytree(ORIGINAL/folder,KIT/folder)
 data=get(Z/'sources.json')
 assert all(sha(src)==digest for src,digest in data['inputs'].items())
 geo=next(v for v in data['stage']if v['instance']=='temple')
 assert sha(KIT/(MAT+'temple.bytes'))==geo['bytesSha'] and sha(geo['mesh'])==geo['sha']
 edit(PROD+'Peak.cs',source=Y/'Peak.cs')
 edit(PROD+'Meadow.cs',source=Y/'Meadow.cs')
 edit(C6+'Performance.cs',[('Lesson(ref a,t);Anteroom.Shape(ref a,t);break;',
 'Lesson(ref a,t);if(Peak.Shot!=2||t>=0)Anteroom.Shape(ref a,t);Peak.Shape(ref a,t);break;')])
 edit(C6+'Tailor.cs',[('if(b.onDeck)r=Performance.FlightTilt(b.time)*Q.Euler(0,83-s*5,0);',
 'if(Peak.Shot==1&&s<0)r=r*Q.Euler(-24*Peak.Heel,0,0);\n        if(b.onDeck)r=Performance.FlightTilt(b.time)*Q.Euler(0,83-s*5,0);')])
 # Keep original screen spacing ratios, adapt the metres and each ground contact to the broad slope.
 h=height(load_ground());z0=h(XC,YC)
 pts=get(PARTIAL/HERO/'keyframes.json')['impacts'];points=[]
 for slot,frame,sec,x,z,v in reversed(pts):
  x*=1.56;z*=1.45
  xx,yy=survey(x,z);hg=h(xx,yy);assert abs(hg-z0)<.45
  points.append(dict(index=20-slot,originalSurvey=[x,z],world=[xx,yy,hg],height=hg-z0))
 samples=','.join(f"{p['height']:.7f}f"for p in points)
 put(Y/'slope.json',dict(origin=[XC,YC,z0],basis=ANGLE,points=points))
 edit(C6+'Lesson.cs',[
 ('    static V GroundPoint(int j) {','    static readonly float[] TerrainY={'+samples+'};\n    static V GroundPoint(int j) {'),
 ('return p.normalized*Mathf.Max(p.magnitude,1.07f);','p=p.normalized*Mathf.Max(p.magnitude,1.07f);\n        return P(p.x*1.56f,TerrainY[j],p.z*1.45f);'),
 ('1.46f*sx','2.249f*sx'),('2.476f+.224f*depth*radius,.98f*depth*radius','2.963f+.329f*depth*radius,1.444f*depth*radius'),
 ('P(0,2.476f,0)','P(0,2.963f,0)'),('P(0,2.563f+j*.014f)','P(0,3.048f+j*.014f)'),
 ('1.44f*extent','2.198f*extent'),('1.032f*extent','1.492f*extent'),('X*2.09f,Z*1.35f','X*3.04f,Z*1.90f'),
 ('(1-.79f*fly)*(1-E(t,15.19f,15.53f))','(1+.177f*appear)*(1-.79f*fly)*(1-E(t,15.19f,15.53f))'),
 ('float h=2.56f*(1-fall*fall)+.597f+', 'float h=3.32f*(1-fall*fall)+.797f+'),
 ('float k=L(1,.69f,E(fall,.67f,1))*(1-.3f*gather);','float k=L(1.127f,.91f,E(fall,.67f,1))*(1-.45f*gather);'),
 ('P(1.29f,.065f,-.267f)','P(1.29f,.128f,-.267f)'),
 ('shadow.Mist(P(p.x,.004f,p.z)','shadow.Mist(P(p.x,.0687f,p.z)'),
 ('    void Fracture(){','''    void SoleDust(V toe,float u,float size){
        if(opt.white||u<=0||u>=1)return;
        for(int i=0;i<43;i++){
            float phi=i*2.4f+opt.seed;
            var dir=P(S(phi),0,C(phi));
            float flight=U(u,.215f*R(i+239),.623f+.34f*R(i+371));
            if(flight<=0||flight>=1)continue;
            V p=toe+dir*(.076f+size*flight*(.2f+.7f*R(i+39)))+Y*(.009f+size*flight*(1-flight)*R(i+51)*.9f);
            var tint=Col(i%4==1?0xb0aea2:0x73848a,.53f*(1-flight));
            echo.Streak(p,p-dir*(.003f+.009f*R(i+28))-Y*.004f,Y*.004f,tint);
        }
    }
    void Fracture(){'''),
 ('V d=a+dir*.079f','V d=a+dir*.095f'),
 ('if(at<=u) {','a.y=.017f+.051f*a.x+.0037f*a.z; d.y=.017f+.051f*d.x+.0037f*d.z; if(at<=u) {'),
 ('Spray(P(),U(t,2.21f,2.78f),31,.61f,Col(0xd3cebb,.59f));',
 '''if(Peak.Shot==1) {
            SoleDust(P(1.54f,.018f,.046f),U(Peak.Seconds,2.581f,2.895f),.16f);
            SoleDust(P(1.55f,.018f,.048f),U(Peak.Seconds,3.244f,3.91f),.57f);
        }
        Spray(P(),U(t,2.19f,3.26f),88,1.288f,Col(0xd3e6ee,.7f));''')])
 edit(PROD+'TempleRig.cs',[
 ('stage=new C6.Stage(parent);','if(key=="ep05_s6_st5"){yaw=%ff;Origin=ToUnity(%ff,%ff,%ff);}\n        stage=new C6.Stage(parent);'%(ANGLE,XC,YC,z0)),
 ('        art=new C1.Workshop(parent);','        if(!Solo){\n        art=new C1.Workshop(parent);'),
 ('        var track=ReadBinary("lesson");','        }\n        var track=ReadBinary("lesson");'),
 ('        var mesh=art.Shadow(art.root,P(),1.22f,.81f,.62f);','        if(!Solo){var mesh=art.Shadow(art.root,P(),1.22f,.81f,.62f);'),
 ('mesh.name="Student contact";','mesh.name="Student contact";}'),
 ('airStrength=.72f','airStrength=.84f')])
 edit(MAT+'S58Sky.shader',[('float3(-.325,.168,1.0)','float3(-.38,.201,1.0)'),('     return float4(c,1);','''     // Mountain fog at several actual heights. These bands parallax during the descent.
     float high=smoothstep(1.6,9.2,_WorldSpaceCameraPos.y);
     for(int id=0;id<3;id++){
       float dy=_WorldSpaceCameraPos.y+3.3+id*5.7;
       float depth=dy/max(-v.y,.02);
       float2 cloud=(_WorldSpaceCameraPos.xz+v.xz*depth)*float2(.066,.159);
       float density=fb(cloud+.037*_LessonSec+float2(id*21.,id*13.));
       density=smoothstep(.29,.83,density)*smoothstep(.0,.18,-v.y)*(.8+.2*high);
       c+=float3(.057,.097,.127)*density;
     }
     return float4(c,1);'''),('smoothstep(.0437,.0451,r)','smoothstep(.0508,.0522,r)')])
 edit(MAT+'S58Land.shader',[
 ('float _LessonSec, _FirstLight;','float _LessonSec, _FirstLight, _Takeoff;'),
 ('float3 far=float3(.101,.212,.292);','float3 far=float3(.090,.169,.261);'),
 ('float mist=.5+.5*sin','''float radial=length(i.wp.xz);
      float aerial=smoothstep(8.,28.,_WorldSpaceCameraPos.y);
      float valley=smoothstep(8.,22.,radial)*(.35+.65*aerial);
      float cloud=n(i.wp.xz*.103+float2(.071,.037)*_LessonSec)+.47*n(i.wp.xz*.187+.18*_LessonSec);
      c+=valley*float3(.064,.086,.153)*smoothstep(.32,1.17,cloud);
      c+=float3(.046,.087,.12)*saturate((aerial-.31)*.87)*smoothstep(9.,24.,d)*cloud;
      float pulse=saturate(1.-abs(radial-(_LessonSec-6.08)*4.1)*3.);
      c+=float3(.051,.104,.125)*pulse*exp(-.61*radial)*(1.-_Takeoff);
      float mist=.5+.5*sin''')])
 edit(PROD+'Scout.cs',source=Y/'Scout.cs')
 edit(EDIT+'Capture.cs',[
 ('new string[]{"color","white"}','new string[]{"foot","sole","color","white"}'),
 ('int length=!support?720:', 'bool step=pass=="foot"||pass=="sole";int length=step?96:!support?720:'),
 ('pass=="white"||support,support?pass:"ep05_s6_st5"','pass=="white"||pass=="sole"||support,support?pass:step?"ep05_s6_st4a":"ep05_s6_st5"'),
 ('if(support)rig.Support(k);else rig.Pose(k);','if(support)rig.Support(k);else if(pass=="scout")rig.Scout(k);else rig.Rise(k);'),
 ('0,14,45,69,90,112,127,149,180,212,247,270,292,317,343,359,373,403,431,450,467,487,520,545,569,588,611,623,639,648,675,703,719',
 '0,9,19,32,43,55,60,65,73,76,78,79,80,82,86,90,95,102,111,116,123,130,136,141,146,151,162,181,209,218,245,270,293,319,347,357,368,377,388,398,413,437,452,470,475,489,508,518,539,552,569,585,606,613,622,629,638,645,650,666,686,705,719'),
 ('c1X,c1Y,c1Hip,c1IKarm,c1IKleg','studentPresent'),
 ('var pupil=cam.WorldToViewportPoint(rig.xiao.head.position);','int pupil=rig.xiao==null?0:1; if(rig.Solo&&pupil!=0)throw new Exception("Solo stage contains observer");'),
 ('{pupil.x:F6},{pupil.y:F6},{rig.xiao.pelvis.position.y:F6},{rig.xiao.ReachError:F5},{rig.xiao.LegError:F5}','{pupil}'),
 ('c6hipsY,c6hipsH','c6hipsY,c6hipsH,rfE,rfN,rfH,lfE,lfN,lfH,turn,ankleR,ankleL'),
 ('{rig.xyz(rig.Survey(c.b.hips))}', '{rig.xyz(rig.Survey(c.b.hips))},{rig.xyz(rig.Survey(c.b.ankleR))},{rig.xyz(rig.Survey(c.b.ankleL))},{c.b.rot.y:F4},{c.b.ankleR.y:F5},{c.b.ankleL.y:F5}')])
 if (Y/'LessonReview.cs').exists():edit(EDIT+'LessonReview.cs',source=Y/'LessonReview.cs')
 put(Y/'source.json',dict(base=get(Z/'sources.json'),inputs=sources,changes=generated,geometry=geo,clock=sha(KIT/'Assets/Resources/lesson.bytes'),slope=sha(Y/'slope.json')))
 print('Ready',len(generated),'files, original ground',geo['bytesSha'][:12],'west landing',round(z0,5),flush=True)
if __name__=='__main__':assemble()
