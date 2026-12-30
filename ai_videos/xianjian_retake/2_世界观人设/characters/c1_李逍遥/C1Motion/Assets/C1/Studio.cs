using System;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
[ExecuteAlways,DisallowMultipleComponent]
public partial class Studio : MonoBehaviour {
    public Score score;
    public Score[] variants;
    public void SelectScore(int index){
        if(variants==null||index<0||index>=variants.Length||!variants[index])return;
        score=variants[index];Build();PlaceCameras();Evaluate(score.peak);
    }
    public Camera[] cameras;
    public View view=View.Wide;
    public Version pass=Version.Composite;
    public bool showActor=true,showTarget=true,showWeapon=true,showOrigin=true,showCore=true,showPath=true,showLight=true,showResponse=true;
    public bool guides=false;
    public bool loop=true;
    public float frame;
    [Range(.05f,2)]public float speed=1;
    [NonSerialized]public Workshop art;
    [NonSerialized]public Performer actor;
    [NonSerialized]public Cues cues;
    [NonSerialized]public Spell spell;
    [NonSerialized]public PracticeTarget[] targets;
    Score loaded;
    Transform receiver,footprint;
    float last=-1;
    double prior;
    public Camera Lens=>cameras[(int)view];
    public bool Ready=>art!=null&&art.root!=null&&loaded==score&&actor!=null;
    public void ResetStage(){
        if(art!=null)art.Dispose();
        art=null;loaded=null;last=-1;
    }
    public void Build(){
        ResetStage();
        if(!score||!score.motion||cameras==null||cameras.Length<10)throw new InvalidOperationException("C1: Scene dependency missing");
        art=new Workshop(transform);
        var hub=art.root;
        cues=Node(hub,"00 • Motion channels").gameObject.AddComponent<Cues>();
        actor=new Performer(art,Node(hub,"01 • Performer"));
        footprint=art.Shadow(actor.root,U*.0016f,1.43f,1.78f,.49f);
        receiver=Node(hub,"08 • Reactions");
        targets=new PracticeTarget[score.targetCount];
        for(int j=0;j<targets.Length;j++){
            V mark=score.mark;
            if(j==1)mark+=new V(-.85f,0,1.225f);
            if(j==2)mark+=new V(.28f,0,1.995f);
            if(j>0&&score.support!=null&&j<=score.support.Length)mark=score.support[j-1];
            targets[j]=new PracticeTarget(art,receiver,mark,j);
            if(score.key==1016)targets[j].stature=j==0?.978f:j==1?1.338f:1.484f;
            if(score.key==1014&&score.variant=="three")targets[j].stature=j==0?.91f:j==1?1.09f:1.19f;
        }
        var floor=art.Quad(hub,"Meters • rehearsal floor",art.Dye("4B5960",6),V.zero,300,300);
        floor.localRotation=Q.Euler(-90,0,0);
        floor.GetComponent<Renderer>().receiveShadows=true;
        spell=new Spell(art,score,hub);loaded=score;
    }
    public void Evaluate(float sample){
        if(!Ready)Build();
        World(false);
        bool matte=pass==Version.White;
        art.Materials(matte);
        foreach(var cam in cameras)if(cam){
            cam.clearFlags=matte?CameraClearFlags.SolidColor:CameraClearFlags.Skybox;
            cam.backgroundColor=matte?new Color(.49f,.49f,.49f):new Color(.09f,.18f,.26f);
        }
        frame=Clamp(sample,0,score.end);last=frame;
        score.motion.SampleAnimation(cues.gameObject,frame/score.fps);
        Casting.Pose(actor,score,cues,frame,join);
        Toggle(actor.root.parent,showActor);Toggle(receiver,showTarget);
        footprint.position=new V(actor.pelvis.position.x,.0016f,actor.pelvis.position.z);
        if(score.key>=2004)footprint.rotation=Quaternion.Euler(90,0,0);
        if(score.key==2013||score.key==2014)footprint.gameObject.SetActive(false);
        for(int j=0;j<targets.Length;j++) {
            targets[j].mark=score.Station(j);targets[j].lookAt=score.origin;
            float response=Max(0,cues.reaction)*score.reactionGain;
            if((score.key==1001||score.key==1005||score.key==1007||score.key==1011)&&j>0)response=0;
            if(score.key==1011&&score.variant=="failure")response=0;
            float loss=score.key==1011&&score.variant!="failure"&&j==0?Ease(175,score.settle,frame):0;
            if(score.Care){
                targets[j].lookAt=targets[j].mark+score.CastFace*2.1f;
                bool low=score.key==1010&&score.variant=="main";
                targets[j].Attend(low?1-cues.resolve:0,Sin(frame*.037f),response);
            }else{
                targets[j].Act(response,Sin(frame*.037f+.7f*j),0);
                if(score.key==1011&&j==0)targets[j].Depart(loss,score.variant=="failure"?0:.74f*Gate(161.4f,162,163,164.25f,frame));
            }
        }
        for(int j=0;j<cameras.Length;j++)if(cameras[j]&&cameras[j].enabled!=(j==(int)view))cameras[j].enabled=j==(int)view;
        spell.Act(frame,cues,actor,Lens,this);
        World(true);
    }
    void OnEnable(){last=-1;prior=Time.realtimeSinceStartupAsDouble;}
    void OnDisable()=>ResetStage();
    void OnValidate(){last=-1;}
    void Update(){
        if(!score||!score.motion||cameras==null||cameras.Length<10)return;
        if(Application.isPlaying&&loop){
            double now=Time.realtimeSinceStartupAsDouble;
            float t=frame+Min(.08f,(float)(now-prior))*speed*score.fps*join.tempo;
            prior=now;Evaluate(join.First(score)+Repeat(t-join.First(score),join.Last(score)-join.First(score)+1));
        }else if(!Ready||Abs(frame-last)>.0001f)Evaluate(frame);
    }
    public static void Look(Camera cam,V eye,V aim,float vfov,bool overhead=false){
        cam.transform.position=eye;cam.transform.rotation=Q.LookRotation(aim-eye,overhead?F:U);
        cam.fieldOfView=vfov;cam.nearClipPlane=.03f;cam.farClipPlane=125;
        cam.allowMSAA=true;cam.allowHDR=false;cam.clearFlags=CameraClearFlags.Skybox;
        cam.backgroundColor=new Color(.09f,.18f,.26f);cam.useOcclusionCulling=false;
    }
    public void PlaceCameras(){
        if(art!=null&&art.root!=null)World(false);
        V m=score.frameCentre,o=score.origin,b=score.mark;
        float focal=score.wideFocalLength,angle=2*Atan(10.125f/focal)*Rad2Deg;
        float dist=score.verticalSpan/(2*Tan(angle*.5f*Deg2Rad));
        V fwd=score.Care?score.CastFace:(b-o).normalized, flank=V.Cross(U,fwd);
        V mid=o+fwd*.21f+U*.946f;
        Look(cameras[0],m+new V(0,.125f,-.992f)*dist,m,angle);
        Look(cameras[1],mid+fwd*2.14f+U*.012f,mid-U*.068f,65);
        Look(cameras[2],mid-flank*4.8f+U*.24f,mid,29);
        Look(cameras[3],mid-fwd*4.75f+U*.28f,mid,30);
        Look(cameras[4],mid+fwd*3.38f+flank*2.87f+U*.28f,mid-U*.039f,33);
        if(score.key==1002)Look(cameras[4],mid+fwd*1.45f+flank*1.58f+U*.17f,mid,59);
        Look(cameras[5],new V(0,10,.36f),new V(0,0,.36f),31,true);
        Look(cameras[6],score.heroCamera,score.heroAim,score.heroFov);
        V hand=o+fwd*.84f+U*1.373f;
        Look(cameras[7],hand+fwd*.72f+flank*.94f+U*.15f,hand+U*.027f,33);
        V target=b+score.crossing;
        Look(cameras[8],target+new V(.85f,.32f,-2.46f),target,39);
        Look(cameras[9],m+new V(1.88f,3.88f,-7.84f),m,30);
        if(score.key>=2000){
            V action=o+fwd*score.crossing.z+U*score.crossing.y;
            Look(cameras[1],mid+fwd*3.39f-flank*.41f+U*.32f,mid+U*.25f,35);
            Look(cameras[2],m-flank*5.42f+U*.16f,m-U*.05f,28);
            Look(cameras[3],m-fwd*5.66f-flank*1.31f+U*.26f,m,34);
            Look(cameras[4],m+fwd*3.85f-flank*4.11f+U*.46f,m,33);
            Look(cameras[7],action-flank*1.38f+fwd*.51f+U*.22f,action,33);
            Look(cameras[8],action+flank*2.25f-fwd*.54f+U*.28f,action,34);
            if(score.key==2008){
                var brace=o+flank*.295f-fwd*.045f;
                Look(cameras[7],brace+flank*1.27f-fwd*.82f+U*.36f,brace+U*.208f,34);
                Look(cameras[8],o+flank*2.09f+fwd*1.29f+U*.55f,o+U*.56f,36);
            }
            if(score.key==2011){
                var rail=o+flank*.426f+fwd*.743f;
                Look(cameras[7],rail+flank*1.117f+fwd*.23f+U*.665f,rail+U*.093f,29);
                Look(cameras[8],rail-flank*.51f+fwd*1.47f+U*.569f,rail+U*.165f,34);
            }
            if(score.key==2013||score.key==2014){
                var centre=o+U*1.113f;
                Look(cameras[2],centre-flank*5.81f+U*.212f,centre,30);
                var platform=o+U*.312f;
                Look(cameras[7],platform+flank*1.41f-fwd*.491f+U*.24f,platform,37);
                Look(cameras[8],o+flank*2.21f+fwd*1.81f+U*1.81f,o+U*1.38f,37);
            }
            if(score.key==2015){
                var centre=o+fwd*.69f+U*.809f;
                Look(cameras[7],centre+flank*1.236f-fwd*.414f+U*.46f,centre,36);
                Look(cameras[8],centre+flank*1.36f+fwd*.31f+U*.148f,centre,32);
            }
            if(score.key==2019){
                Look(cameras[1],o+fwd*4.83f-flank*.41f+U*1.52f,o+U*1.04f,35);
                Look(cameras[7],o-flank*2.38f+fwd*.15f+U*1.29f,o+U*1.082f,37);
                Look(cameras[8],o+flank*3.15f+U*.296f,o+U*.39f,31);
            }
            if(score.key==2020||score.key==2021){
                var pillow=o+fwd*.725f+U*.905f;
                Look(cameras[7],pillow+flank*1.29f+fwd*.072f+U*.494f,pillow,32);
                Look(cameras[8],pillow+flank*1.38f-fwd*.39f+U*.226f,pillow,30);
            }
            if(score.key==2022||score.key==2024||score.key==2025){
                var settle=o+U*.339f-fwd*.28f;
                Look(cameras[7],settle+flank*2.28f-fwd*.32f+U*.595f,settle,36);
                Look(cameras[8],settle-flank*2.63f+fwd*.57f+U*.27f,settle,32);
            }
            if(score.key==2024){
                var chest=o+U*1.039f+fwd*.116f;
                Look(cameras[7],chest+flank*1.785f+fwd*.4f+U*.14f,chest-U*.104f,43);
                Look(cameras[8],chest-flank*1.57f+U*.074f,chest,36);
            }
            if(score.key==2026){
                var low=o+U*.404f+fwd*.178f;
                Look(cameras[7],low+flank*1.804f+fwd*.717f+U*.536f,low+U*.233f,43);
                Look(cameras[8],low-flank*2.34f+fwd*1.03f+U*1.13f,low,42);
            }
            if(score.key==2006){
                var stop=o-flank*.64f-fwd*.144f;
                var grip=stop+U*.176f;
                Look(cameras[1],stop+fwd*3.07f+U*1.107f,stop+U*.45f,36);
                Look(cameras[6],stop-flank*2.09f+fwd*1.69f+U*.857f,stop+U*.516f,35);
                Look(cameras[7],grip-flank*1.83f+fwd*1.32f+U*.14f,grip,37);
                Look(cameras[8],stop+fwd*1.92f+U*.456f,stop+U*.204f,41);
            }
            if(score.key==2004){
                Look(cameras[7],action+fwd*1.37f-flank*1.58f+U*.097f,action,44);
                Look(cameras[8],action-flank*2.61f+fwd*.48f,action-U*.14f,38);
            }
            if(score.key==2005||score.key==2007){
                Look(cameras[7],action-flank*1.28f+fwd*1.48f+U*.153f,action-U*.098f,36);
                Look(cameras[8],action+flank*1.53f+fwd*1.73f+U*.06f,action-U*.097f,37);
            }
        }
        if(cameras.Length>=15){
            bool giant=score.key==1003||score.key==1014&&score.variant!="dry";
            float half=score.verticalSpan*.5f;
            float cross=Max(4.45f,score.verticalSpan+.8f);
            float coverage=score.targetCount==0?3.25f:Max(5.0f,cross);
            float offset=score.targetCount==0?.41f:(giant?2.38f:1.62f);
            V aim=m+U*(giant?-.064f:.035f);
            Look(cameras[10],aim+(fwd-.217f*flank).normalized*(offset+coverage*1.34f)+U*1.46f,aim,36);
            Look(cameras[11],aim-flank*(half*3.67f),aim,35);
            Look(cameras[12],aim-(fwd+.217f*flank).normalized*(offset+coverage*1.38f)+U*1.31f,aim,36);
            Look(cameras[13],aim+(fwd*.711f-flank*.703f)*(half*4.38f)+U*1.52f,aim,34);
            var plan=score.key==1016?new V(0,0,.65f):new V(m.x,0,m.z);
            Look(cameras[14],plan+U*10.14f,plan,score.key==1016?35:giant?31:26,true);
        }
        if(score.Care){
            fwd=score.CastFace;flank=V.Cross(U,fwd);mid=o+fwd*.21f+U*.946f;
            hand=o+fwd*1.023f+U*1.364f;
            Look(cameras[7],hand+fwd*.82f-flank*1.05f+U*.238f,hand,34);
            var centre=score.targetCount>0?score.mark+U*.869f:o+fwd*.341f+U*.947f;
            if(score.Falling)centre+=U*.22f;
            Look(cameras[8],centre+new V(-.45f,.12f,-3.14f),centre,score.Falling?49:44);
            if(score.targetCount==0){
                Look(cameras[10],centre+fwd*3.76f+U*.22f,centre,39);
                Look(cameras[11],centre-flank*4.27f+U*.14f,centre,34);
                Look(cameras[12],centre-fwd*3.94f+U*.25f,centre,38);
                Look(cameras[13],centre+(fwd*.695f-flank*.72f)*4.52f+U*.52f,centre,32);
                Look(cameras[14],new V(centre.x,6.88f,centre.z),new V(centre.x,0,centre.z),25,true);
            }
        }
        if(score.key==1005){
            V low=b+score.crossing;
            Look(cameras[7],low+new V(.417f,.275f,-1.31f),low,35);
            Look(cameras[8],low+new V(-.03f,.15f,-2.37f),low,39);
            mid=low+new V(.46f,0,0);
            Look(cameras[1],mid+fwd*3.3f-flank*.85f,mid,42);
            Look(cameras[2],mid-flank*4.8f+U*.32f,mid,32);
            Look(cameras[3],mid-fwd*3.8f+flank*.84f,mid,38);
            Look(cameras[4],mid+fwd*2.6f-flank*3.5f,mid,34);
        }
        if(score.key==1007){
            V eye=o+fwd*.422f+U*1.182f;
            Look(cameras[1],eye+fwd*1.29f-flank*.42f+U*.197f,eye,66);
        }
        if(score.key==1017){
            V step=o+fwd*.35f+Quaternion.LookRotation(fwd,U)*score.egress*.325f;
            V centreStep=step+U*.912f;
            Look(cameras[1],centreStep+fwd*2.45f-flank*.276f+U*.352f,centreStep,51);
            Look(cameras[7],centreStep+fwd*1.243f-flank*1.274f+U*.424f,centreStep+U*.219f,41);
            Look(cameras[8],step-flank*1.553f-fwd*1.217f+U*.491f,step+U*.241f,46);
            Look(cameras[0],m+new V(0,.411f,-.912f)*dist,m,angle);
            Look(cameras[9],new V(.42f,5.79f,-8.37f),new V(.65f,.96f,-.6f),40);
            Look(cameras[14],new V(.49f,13.17f,-.46f),new V(.49f,0,-.46f),31,true);
        }
        if(score.key==1016){
            Look(cameras[0],m+new V(0,.50f,-.8660254f)*dist,m,angle);
            V blade=o+score.emergence;
            Look(cameras[1],blade+new V(-4.24f,.98f,.40f),blade,32);
            Look(cameras[2],blade+new V(.0f,.32f,-5.16f),blade,31);
            Look(cameras[3],blade+new V(4.55f,.24f,-1.43f),blade,34);
            Look(cameras[4],blade+new V(-3.24f,2.15f,3.4f),blade,38);
            Look(cameras[7],blade+new V(1.47f,.126f,-1.52f),blade+new V(.891f,-.402f,-.041f),38);
            Look(cameras[8],blade+new V(-1.38f,.68f,-1.37f),blade+new V(-1.13f,.52f,.081f),35);
        }
        if(score.key==1003||(score.key==1014&&score.variant!="dry")){
            V heart=o+score.emergence+U*1.45f;
            V front=new V(-.96f,0,.25f),sag=V.Cross(U,front);
            Look(cameras[1],heart+front*4.95f+U*1.68f,heart+U*.22f+front*.43f,46);
            Look(cameras[2],heart-sag*6.9f+U*.32f,heart+front*.49f,33);
            Look(cameras[3],heart-front*6.49f+U*.43f,heart,38);
            Look(cameras[4],heart+front*3.53f+sag*2.68f+U*1.85f,heart+front*.34f,48);
            Look(cameras[5],new V(0,13,.36f),new V(0,0,.36f),33,true);
            Look(cameras[7],heart+front*2.07f-sag*2.43f+U*1.93f,heart+front*1.05f+U*.87f,33);
            Look(cameras[9],m+new V(1.81f,4.99f,-9.75f),m,31);
            if(score.key==1014&&score.variant!="dry"){
                var bowl=o+score.emergence;heart=bowl+U*2.013f;
                front=new V(-.914f,0,-.407f);sag=V.Cross(U,front);
                Look(cameras[1],heart+front*7.13f+U*1.38f,heart+U*.08f,43);
                Look(cameras[2],heart-sag*8.13f+U*.74f,heart+front*.49f,33.9f);
                Look(cameras[3],heart-front*6.79f+U*1.43f,heart+U*.13f,40);
                Look(cameras[4],heart+front*5.59f-sag*4.71f+U*.66f,heart+front*.14f+U*.078f,39);
                Look(cameras[7],heart+front*.74f-sag*4.95f+U*.507f,heart+front*.82f+U*.257f,49);
                Look(cameras[8],bowl+front*2.4f-sag*3.06f+U*2.11f,bowl+front*1.24f+U*.36f,36);
            }
        }
    }
}
}
