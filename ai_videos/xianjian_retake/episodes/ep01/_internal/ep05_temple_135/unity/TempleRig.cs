using System;
using System.Text;
using System.IO;
using System.Globalization;
using UnityEngine;
using UnityEngine.Rendering;
using C6;
using static C6.Math3;
using static C6.Performance;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;

namespace TempleProduction {
 public sealed partial class TempleRig : IDisposable {
    public C6.Stage stage;
    public Camera Lens=>stage.cam;
    public C1.Workshop art;
    public C1.Performer xiao;
    GameObject house;
    Material sky;
    Texture2D[] dyes;
    Transform[] ground;
    float[] timing;
    public float rigFrame;
    public V target;
    public bool clay;
    public float time;
    public string shot;
    public float yaw;
    public V Origin;
    public static V ToUnity(float x,float y,float h)=>new V(x,h,y);
    public V Local(V p)=>Q.Euler(0,-yaw,0)*(p-Origin);
    public V Survey(V p)=>Origin+Q.Euler(0,yaw,0)*p;
    public string xyz(V p){return string.Format(CultureInfo.InvariantCulture,"{0:F6},{1:F6},{2:F6}",p.x,p.z,p.y);}
    public TempleRig(Transform parent,bool matte,string key="ep05_s6_st5") {
        clay=matte;shot=key;
        // Preserve the measured metre scale. The court origin is the landing, X points north, Z west.
        bool road=key.StartsWith("ep05_s2_");
        yaw=road?0:-90;Origin=road?ToUnity(47.632f,-23.138f,1.3453f):ToUnity(.127f,-3.70f,-.1965f);
        stage=new C6.Stage(parent);
        art=new C1.Workshop(parent);xiao=new C1.Performer(art,art.root);art.Materials(clay);
        if(clay)for(int hand=0;hand<2;hand++){
            var palm=xiao.palms[hand];foreach(Renderer r in palm.GetComponentsInChildren<Renderer>())r.enabled=false;
            art.Ball(palm,"Hand contact",art.Dye("E7EBF1",0),V.zero,V.one*.067f);
        }
        var track=ReadBinary("lesson");
        timing=new float[track.Length/4];Buffer.BlockCopy(track,0,timing,0,track.Length);
        sky=new Material(Shader.Find("Temple/Sky"));RenderSettings.skybox=sky;
        Lens.farClipPlane=165;
        Lens.clearFlags=matte?CameraClearFlags.SolidColor:CameraClearFlags.Skybox;
        LoadSet(parent,road?"hill":"temple");
        var keyLight=stage.Root.GetComponentInChildren<Light>();
        keyLight.transform.rotation=Q.Euler(52,31,0);
        keyLight.shadowBias=.023f;keyLight.shadowNormalBias=.097f;
        var mesh=art.Shadow(art.root,P(),1.22f,.81f,.62f);
        mesh.name="Student contact";
        stage.opt=new Layers{white=matte,stage=false,partner=false,airStrength=.72f};
    }
    static byte[] ReadBinary(string name) {
        #if UNITY_EDITOR
        return File.ReadAllBytes(System.IO.Path.Combine(Application.dataPath,"Resources",name+".bytes"));
        #else
        return Resources.Load<TextAsset>(name).bytes;
        #endif
    }
    void LoadSet(Transform parent,string site) {
        var file=ReadBinary(site);
        var shader=Shader.Find("Temple/Set");
        if(!clay){
           var textures=new string[]{"grass_bermuda_01_diff_1k","brown_mud_leaves_01_diff","rough_wood_diff","tree_bark_03_diff","rock_face_03_diff","moss_01_diff_1k"};
           dyes=new Texture2D[textures.Length];
           for(int j=0;j<textures.Length;j++){
              var tex=dyes[j]=new Texture2D(2,2,TextureFormat.RGB24,true);
              if(!tex.LoadImage(ReadBinary(textures[j]+".jpg"),true))throw new Exception(textures[j]);
              tex.wrapMode=TextureWrapMode.Repeat;tex.anisoLevel=4;tex.filterMode=FilterMode.Trilinear;
           }
        }
        house=new GameObject("Stage • "+site);house.transform.SetParent(parent,false);
        house.transform.SetPositionAndRotation(Local(V.zero),Q.Euler(0,-yaw,0));
        using(var br=new BinaryReader(new MemoryStream(file))){
           int count=br.ReadInt32();ground=new Transform[count];
           for(int i=0;i<count;i++){
              string name=Encoding.UTF8.GetString(br.ReadBytes(br.ReadInt32()));
              int role=name.StartsWith("ground.")?1:name.StartsWith("wall.")||name.StartsWith("overhead.")?2:
                 name.EndsWith("树皮")?3:name.StartsWith("rootstone.")||name.StartsWith("floor.")?4:
                 name.StartsWith("canopy.")?5:name.StartsWith("soft.")?6:0;
              Vector4 rgb=new Vector4(br.ReadSingle(),br.ReadSingle(),br.ReadSingle(),role);
              int nv=br.ReadInt32(),nt=br.ReadInt32();
              V[] v=new V[nv];int[] idx=new int[nt*3];
              for(int k=0;k<nv;k++)v[k]=P(br.ReadSingle(),br.ReadSingle(),br.ReadSingle());
              Buffer.BlockCopy(br.ReadBytes(nt*12),0,idx,0,nt*12);
              var m=new Mesh(){name=name,indexFormat=IndexFormat.UInt32};
              m.vertices=v;m.triangles=idx;m.RecalculateBounds();m.RecalculateNormals();
              Transform node=C1.Workshop.Node(house.transform,name);
              node.gameObject.AddComponent<MeshFilter>().sharedMesh=m;
              var mat=new Material(shader);mat.SetFloat("_Clay",clay?1:0);mat.SetVector("_Pigment",rgb);
              if(!clay)for(int k=0;k<dyes.Length;k++)mat.SetTexture("_Dye"+k,dyes[k]);
              var renderer=node.gameObject.AddComponent<MeshRenderer>();renderer.sharedMaterial=mat;
              renderer.shadowCastingMode=ShadowCastingMode.TwoSided;
              if(role==6||name.StartsWith("litter.")||name.StartsWith("inlay."))renderer.shadowCastingMode=ShadowCastingMode.Off;
              ground[i]=node;
           }
        }
    }
    void Student(float t,float p) {
        // Eye lead, an involuntary step back, shielding, following the one returning sword, then a bow.
        float rise=E(p,-1.32f,-.06f)-E(p,.65f,2.56f);
        float lift=E(p,5.61f,6.41f)-E(p,6.61f,7.04f);
        float circle=E(p,7.31f,7.82f)-E(p,9.19f,10.03f);
        float flare=E(p,8.84f,10.33f)-E(p,10.51f,11.6f);
        float up=E(p,11.77f,12.73f)-E(p,15.62f,16.43f);
        float recoil=E(p,15.78f,16.57f)-E(p,17.3f,18.23f);
        float flying=E(p,17.82f,19.4f)-E(p,21.64f,22.42f);
        float returned=E(p,22.1f,22.54f)-E(p,23.42f,24.08f);
        float bow=E(p,23.91f,26.13f);
        float distance=E(p,16.15f,16.6f)-E(p,23.8f,24.55f);
        float breath=S(t*2.63f)*.0061f;
        float wind=.09f+.074f*S(t*3.3f)+.53f*flare+.68f*recoil+.37f*flying;
        float duck=flare*.55f+recoil;
        float change=E(t,6.32f,8.81f)-E(t,9.38f,10.05f);
        V observe=P(1.72f*(1-E(p,-1.5f,1)),1.53f+1.92f*rise+.99f*lift+1.63f*up+1.076f*flying+1.56f*returned-.92f*recoil-.62f*change-.24f*circle,
            -.81f*S((p-7.84f)*6.71f)*circle-.52f*recoil-.19f*change);
        V basePos=P(-3.424f,-.156f,.281f);
        float tilt=4-10*rise-6*up-5*lift-10*flare+4*recoil+17*bow;
        V hip=P(-.042f*duck,.915f+breath-.119f*duck-.068f*bow,.039f-.146f*distance+.072f*bow);
        float blink=0;
        foreach(float at in new float[]{.7f,3.19f,6.47f,8.872f,14.04f,19.73f,24.53f,28.58f})blink=Mathf.Max(blink,Arc(t,at,at+.143f));
        xiao.Body(basePos,Q.Euler(0,101,0),hip,P(tilt,-5-13*flare+11*recoil+4*S(t*2.4f)*circle,3*recoil-5*flare),P(4*bow,0,0),
            observe,.879f,.18f*S(t*3.2f)+flare+recoil-.4f*bow,blink,wind);
        for(int j=0;j<2;j++) {
           int side=j*2-1;
           xiao.Foot(j,P(.14f*side,0,.058f*side-.237f*distance*(1-j)),side*14,0,
              j==0?.073f*(Arc(p,16.15f,16.6f)+Arc(p,23.8f,24.55f)):0);
           var sh=xiao.ankles[j].Find("Contact");
           sh.position+=P(0,basePos.y-.041f*distance,0);
           V wrist=hip+P(side*.272f,.021f,.164f);
           float guard=j==1?.96f*flare+.70f*recoil:.54f*flare+.81f*recoil;
           wrist=V.Lerp(wrist,hip+P(side*.118f,.499f-.14f*j,.388f),guard);
           wrist=V.Lerp(wrist,hip+P(side*.092f,.235f,.423f),.68f*bow+.24f*circle);
           xiao.Hand(j,wrist,P(-side*(.056f+guard),-1+.97f*guard+.38f*bow,.21f+.55f*bow),P(-side,.11f,.74f*guard),
              P(side*.71f,-.88f,-.32f),.32f+.26f*bow,.0f,.13f+.83f*guard);
        }
        xiao.Drape(wind,0,.34f*bow);
        xiao.jaw.localPosition=P(0,-.063f-.006f*(up+returned+flying+.48f*bow),.089f);
        art.root.Find("Student contact").position=basePos+P(-.05f*distance,.004f,0);
    }
    public V Aim;
    void CameraTrack(float v) {
        // One 28 mm dolly from the surveyed st5 eye. Tilt down from the eaves to the teacher.
        V eye=Path(v,(0,P(-.028f,.6005f,-2.159f)),(1.83f,P(-.274f,1.028f,-2.91f)),(3.06f,P(-.651f,1.32f,-4.38f)),
           (4.78f,P(-.688f,1.73f,-6.937f)),(6.71f,P(-.51f,1.79f,-6.482f)),(9.38f,P(-.327f,1.64f,-6.15f)),
           (12.99f,P(.206f,1.68f,-6.124f)),(15.24f,P(.299f,1.81f,-6.32f)),(17.33f,P(.058f,2.043f,-6.638f)),
           (19.32f,P(-.547f,2.64f,-7.111f)),(21.44f,P(-.845f,3.331f,-7.26f)),(23.14f,P(-.821f,3.117f,-6.909f)),
           (25.12f,P(-.493f,2.014f,-6.018f)),(26.91f,P(-.772f,1.79f,-6.11f)),(28.05f,P(-1.393f,1.684f,-5.42f)),
           (29.99f,P(-2.29f,1.418f,-3.671f)));
        Aim=Path(v,(0,P(1.74f,1.796f,0)),(.52f,P(1.74f,1.604f,0)),(1.72f,P(1.67f,1.318f,0)),(2.91f,P(1.455f,1.289f,0)),
           (4.713f,P(.114f,2.026f,0)),(5.34f,P(-.043f,1.999f,0)),(6.57f,P(-.317f,1.26f,0)),(8.42f,P(-.373f,1.19f,0)),
           (10.13f,P(-.483f,1.68f,0)),(12.19f,P(-.427f,1.48f,0)),(14.23f,P(-.367f,1.594f,0)),
           (15.22f,P(-.369f,1.393f,0)),(17.31f,P(-.295f,1.83f,0)),(19.4f,P(-.31f,1.981f,0)),
           (21.97f,P(-.371f,1.45f,0)),(24.278f,P(-.48f,1.573f,0)),(26.12f,P(-.643f,1.983f,0)),(27.13f,P(-.753f,1.932f,0)),
           (28.223f,P(-1.12f,1.296f,-.133f)),(29.99f,P(-1.627f,1.109f,.056f)));
        Lens.transform.SetPositionAndRotation(eye,Q.LookRotation(Aim-eye,Y));
        Lens.fieldOfView=2*Mathf.Atan(36f*9f/16f/56f)*Mathf.Rad2Deg;
    }
    public void Pose(int index) {
       time=index/24f;rigFrame=timing[index];
       Shader.SetGlobalFloat("_LessonSec",time);
       Shader.SetGlobalFloat("_FirstLight",clay?0:1-E(time,2.234f,4.813f)+E(time,27.44f,29.90f));
       stage.SetPose(ActionId.Lesson,rigFrame,Angle.Master,stage.opt);
       Student(time,stage.t);
       CameraTrack(time);
       // Keep the pale edge readable over the sky in the clean motion file.
       if(clay)Lens.backgroundColor = new Color(.224f,.274f,.319f);
       var g=stage.blades;
       target=g.Count==0?V.zero:g[g.Count-1].tip;
       Shader.SetGlobalVector("_SteelSource",new Vector4(target.x,target.y,target.z,g.Count==0?0:.67f));
    }
    public void Dispose(){
        if(stage!=null) stage.Dispose();
        if(art!=null) art.Dispose();
        foreach(var tr in ground){UnityEngine.Object.DestroyImmediate(tr.GetComponent<MeshFilter>().sharedMesh);UnityEngine.Object.DestroyImmediate(tr.GetComponent<MeshRenderer>().sharedMaterial);}
        if(dyes!=null)foreach(var d in dyes)UnityEngine.Object.DestroyImmediate(d);
        UnityEngine.Object.DestroyImmediate(house);UnityEngine.Object.DestroyImmediate(sky);
    }
 }
}
