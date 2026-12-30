using System;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using V=UnityEngine.Vector3;
using Object=UnityEngine.Object;

namespace C6 {
public static class Export {
    static readonly string Project=Path.GetFullPath(Path.Combine(Application.dataPath,".."));
    static readonly string[] joints={"hip","neck","head","rHip","rKnee","rFoot","lHip","lKnee","lFoot","rShoulder","rElbow","rPalm","lShoulder","lElbow","lPalm","look","focus","camera","forward"};
    static string Var(string name,string fallback)=>Environment.GetEnvironmentVariable("C6_"+name)??fallback;
    static string N(float f)=>f.ToString("0.000000",CultureInfo.InvariantCulture);
    static string Vec(V v)=>N(v.x)+","+N(v.y)+","+N(v.z);
    static string Header=>"frame,time,visible,"+string.Join(",",joints.Select(j=>j+"X,"+j+"Y,"+j+"Z"))+",fov,reach,blades";
    static string Line(C6Player p){
        var g=p.stage;var b=g.b;var c=g.cam.transform;
        var pts=new[]{b.hips,b.neck,b.head,b.hipR,b.kneeR,b.rf,b.hipL,b.kneeL,b.lf,b.shoulderR,b.elbowR,b.palmR,b.shoulderL,b.elbowL,b.palmL,b.look*V.back,g.targetPoint,c.position,c.forward};
        return p.frame+","+N(g.t)+","+(g.visible?1:0)+","+string.Join(",",pts.Select(Vec))+","+N(g.cam.fieldOfView)+","+N(b.reachError)+","+g.blades.Count;
    }
    public static void Boot() {
        string mode=Var("MODE","preview");
        string path=Var("OUT",Path.Combine(Project,"LocalExport"));
        Debug.Log($"C6 START {mode} {SystemInfo.graphicsDeviceType} {SystemInfo.graphicsDeviceName} {Application.unityVersion}");
        Directory.CreateDirectory(path);
        if(!File.Exists(C6Player.Scene)){
            if(mode=="verify")throw new FileNotFoundException(C6Player.Scene);
            if(!AssetDatabase.IsValidFolder("Assets/Scenes"))AssetDatabase.CreateFolder("Assets","Scenes");
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var driver=new GameObject("C6 | J43   /   Motion desk").AddComponent<C6Player>();
            driver.action=ActionId.Lesson;driver.frame=driver.Cue.peak;
            Selection.activeGameObject=driver.gameObject;
            if(!EditorSceneManager.SaveScene(scene,C6Player.Scene))throw new IOException("Cannot write C6 scene");
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(C6Player.Scene,true)};
            AssetDatabase.SaveAssets();
        }
        var loaded=EditorSceneManager.OpenScene(C6Player.Scene,OpenSceneMode.Single);
        foreach(var root in loaded.GetRootGameObjects()){
            if(GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(root)!=0)throw new Exception("Missing script");
        }
        var player=Object.FindAnyObjectByType<C6Player>();
        if(!player)throw new InvalidOperationException("No C6 rig");
        Config();
        var selected=Var("CUES","all");
        string[] keys=selected=="all"?Score.Cues.Select(e=>e.key).ToArray():selected.Split(',');
        string dependency=AssetDatabase.GetAssetDependencyHash(C6Player.Scene).ToString();
        File.WriteAllText(Path.Combine(path,"editor.txt"),Application.unityVersion+"\n"+SystemInfo.graphicsDeviceName+"\n"+C6Player.Scene+"\n"+dependency+"\n"+string.Join("\n",AssetDatabase.GetDependencies(C6Player.Scene)));
        int width=int.Parse(Var("WIDTH","1280"));
        foreach(var key in keys){
            int slot=Array.FindIndex(Score.Cues,e=>e.key==key);
            if(slot<0)throw new ArgumentException(key);
            player.angle=Angle.Master;
            player.layers=new Layers();
            player.Choose((ActionId)slot,0);
            var dest=Path.Combine(path,key);
            Directory.CreateDirectory(dest);
            Debug.Log($"C6 CUE {key} ({slot}) {player.Cue.frames}");
            Process(player,dest,mode,width);
            if(mode=="verify" && (key=="k6002" || key=="k6003" || key=="a612")){
                string test=Path.Combine(dest,"edit-trace");
                Directory.CreateDirectory(test);
                player.layers=new Layers {
                    adjustment=.81f,offsetTime=key=="k6003" ? 250/30f : 82/30f,
                    falloff=.48f,handOffset=new V(.021f,.033f,-.019f),
                    leftOffset=new V(-.011f,.006f,.003f),gazeOffset=new V(1,4,-1)
                };
                string input=JsonUtility.ToJson(player.layers);
                int at=key=="k6003"?250:player.Cue.peak;
                bool active=key!="a612";
                player.Go(at);player.loop=true;player.playbackSpeed=.25f;
                if(active)player.Play();else player.Pause();
                RenderWithPreview(player,test,"trace");
                if(player.frame!=at || player.playbackSpeed!=.25f || !player.loop || player.playing!=active)
                    throw new Exception("Preview state after export "+key);
                File.WriteAllText(Path.Combine(test,"preview.txt"),key+" "+at+" "+N(player.playbackSpeed)+" "+player.loop+" "+player.playing);
                player.Pause();player.playbackSpeed=1;player.loop=false;
                if(JsonUtility.ToJson(player.layers)!=input)throw new Exception("Changed custom export settings");
                var samples=File.ReadAllLines(Path.Combine(test,"pose.csv"));
                for(int f=0;f<player.Cue.frames;f++){
                    player.Go(f);
                    if(samples[f+1]!=Line(player))throw new Exception("Export after probe changed pose at "+f);
                }
                File.WriteAllText(Path.Combine(test,"restored.json"),input);
                player.layers=new Layers();player.Go(0);
            }
            File.WriteAllText(Path.Combine(dest,mode+".ok"),DateTime.UtcNow.ToString("O")+" "+dependency,Encoding.UTF8);
            Debug.Log("C6 DONE "+key);
        }
        player.Pause();
        Debug.Log("C6 FINISH "+mode);
    }
    static void Config(){
        if(SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null)throw new Exception("C6 requires graphics");
        QualitySettings.shadows=ShadowQuality.All;
        QualitySettings.shadowDistance=26;
        QualitySettings.shadowCascades=2;
        QualitySettings.shadowResolution=ShadowResolution.VeryHigh;
        QualitySettings.antiAliasing=4;
        QualitySettings.vSyncCount=0;
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=Color.gray;
    }
    sealed class Take : IDisposable {
        readonly Camera lens;
        readonly RenderTexture rt;
        readonly Texture2D cpu;
        readonly byte[] pixels;
        readonly int width,height;
        public Take(Camera cam,int w){
            width=w;height=w*9/16;lens=cam;
            rt=new RenderTexture(width,height,24,RenderTextureFormat.ARGB32){antiAliasing=4};
            rt.Create();lens.targetTexture=rt;
            cpu=new Texture2D(width,height,TextureFormat.RGB24,false);
            pixels=new byte[width*height*3];
        }
        void Capture(){
            var prev=RenderTexture.active;
            try{
                lens.Render();
                RenderTexture.active=rt;
                cpu.ReadPixels(new Rect(0,0,width,height),0,0,false);
            }finally{RenderTexture.active=prev;}
        }
        public void Png(string path) {Capture();File.WriteAllBytes(path,cpu.EncodeToPNG());}
        public void Jpg(string path) {Capture();File.WriteAllBytes(path,cpu.EncodeToJPG(96));}
        public void StreamTo(Stream s){
            Capture();cpu.GetRawTextureData<byte>().CopyTo(pixels);
            s.Write(pixels,0,pixels.Length);
        }
        public void Dispose(){
            lens.targetTexture=null;
            rt.Release();Object.DestroyImmediate(cpu);Object.DestroyImmediate(rt);
        }
    }
    public static void RenderSelected(C6Player p,string path){
        RenderWithPreview(p,path,"export");
    }
    static void RenderWithPreview(C6Player p,string path,string mode){
        float speed=p.playbackSpeed;bool loop=p.loop;
        int frame=p.frame;var angle=p.angle;var layer=p.layers;bool was=p.playing;p.Pause();
        try{
            Config();p.angle=Angle.Master;p.layers=JsonUtility.FromJson<Layers>(JsonUtility.ToJson(layer));
            p.layers.white=p.layers.bare=false;p.Refresh();
            Process(p,path,mode,1280);
        }finally{
            p.Pause();
            p.layers=layer;p.angle=angle;p.playbackSpeed=speed;p.loop=loop;
            if(was)p.Play();
            p.Go(frame);
        }
    }
    // Verify edits against the final posed body, including the contact and roll frames.
    static void EditCheck(Body body,int frame,StreamWriter results) {
        var delta=new V(.045f,.033f,-.019f);
        float time=body.time;
        var settings=new Layers{adjustment=1,offsetTime=time};
        var test=body;
        Stage.ApplyEdits(ref test,time,settings);
        if(!test.Equals(body))throw new Exception("Zero offset drift "+frame);
        settings.offsetTime=time+1f;
        settings.handOffset=delta;settings.leftOffset=-delta;settings.gazeOffset=new V(3,5,-2);
        Stage.ApplyEdits(ref test,time,settings);
        if(!test.Equals(body))throw new Exception("Edit outside window "+frame);
        settings.offsetTime=time;
        settings.handOffset=settings.leftOffset=V.zero;
        Stage.ApplyEdits(ref test,time,settings);
        if(!test.palmL.Equals(body.palmL)||!test.palmR.Equals(body.palmR)||Quaternion.Angle(test.look,body.look)<1)
            throw new Exception("Gaze edit drift "+frame);
        settings.gazeOffset=V.zero;
        float Shift(bool right,float fall) {
            var cur=body;
            settings.handOffset=right?delta:V.zero;
            settings.leftOffset=right?V.zero:-delta;
            settings.offsetTime=time+settings.falloff*fall;
            Stage.ApplyEdits(ref cur,time,settings);
            V orig=right?body.palmR:body.palmL;
            V palm=right?cur.palmR:cur.palmL;
            V elbow=right?cur.elbowR:cur.elbowL;
            V shoulder=right?cur.shoulderR:cur.shoulderL;
            if(right?(!cur.palmL.Equals(body.palmL)||!cur.elbowL.Equals(body.elbowL)):
                     (!cur.palmR.Equals(body.palmR)||!cur.elbowR.Equals(body.elbowR)))
                throw new Exception("Other arm moved "+frame);
            float dist=(palm-orig).magnitude;
            float limit=delta.magnitude*(fall==0?1f:.5f);
            if(!cur.hips.Equals(body.hips)||!cur.rf.Equals(body.rf)||!cur.lf.Equals(body.lf)||
               float.IsNaN(dist)||dist>limit+.0001f||Mathf.Abs((elbow-shoulder).magnitude-.321f)>.002f||
               Mathf.Abs((palm-elbow).magnitude-.352f)>.002f)
                throw new Exception("Hand edit exceeded bound "+frame+" "+dist);
            return dist;
        }
        results.WriteLine(frame+",pass,pass,pass,"+N(Shift(true,0))+","+N(Shift(false,0))+","+N(Shift(true,.5f))+","+N(Shift(false,.5f)));
    }
    static void Process(C6Player p,string dest,string mode,int w){
        string F(string file)=>Path.Combine(dest,file);
        bool verify=mode=="verify", preview=mode=="preview", export=mode=="export", plates=mode=="plates", videos=mode=="video";
        if(!(preview||export||verify||plates||videos||mode=="trace"))throw new ArgumentException(mode);
        p.angle=Angle.Master;p.layers.white=false;p.layers.bare=false;p.Go(p.Cue.peak);
        if(export||plates||preview||verify){
            using(var take=new Take(p.stage.cam,w)){
                foreach(Angle a in Enum.GetValues(typeof(Angle))){
                    p.angle=a;p.Refresh();
                    take.Png(F(a.ToString()+".png"));
                }
                p.angle=Angle.Master;p.layers.bare=true;p.Refresh();take.Png(F("bare.png"));
                var fx=p.layers.fx;var response=p.layers.response;
                p.layers.bare=false;p.layers.fx=false;p.layers.response=false;p.Refresh();
                take.Png(F("core.png"));p.layers.fx=fx;p.layers.response=response;
                p.layers.white=true;p.Refresh();take.Png(F("white.png"));
                p.layers.white=false;p.Refresh();
                if(!verify){
                    foreach(var f in p.Cue.beats.Concat(new[]{0,p.Cue.frames-1}).Distinct().OrderBy(a=>a)){
                        p.Go(f);
                        take.Jpg(F($"f{f:0000}.jpg"));
                    }
                }
            }
        }
        if(mode=="trace"||preview||verify||export||videos){
            using(var edits=verify?new StreamWriter(F("adjustments.csv"),false,Encoding.UTF8):null)
            using(var grid=new StreamWriter(F("pose.csv"),false,Encoding.UTF8))
            using(var contact=new StreamWriter(F("contact.csv"),false,Encoding.UTF8))
            using(var edges=new StreamWriter(F("swords.csv"),false,Encoding.UTF8))
            using(var bounds=new StreamWriter(F("screen.csv"),false,Encoding.UTF8)){
                grid.WriteLine(Header);
                edits?.WriteLine("frame,zeroEdit,outsideWindow,gazeOnly,right,left,rightHalf,leftHalf");
                contact.WriteLine(Stage.ContactHeader);
                edges.WriteLine("frame,blade,gripX,gripY,gripZ,tipX,tipY,tipZ,pommelX,pommelY,pommelZ");
                bounds.WriteLine("frame,left,bottom,right,top,swordLeft,swordBottom,swordRight,swordTop");
                p.layers.white=false;p.layers.bare=false;p.angle=Angle.Master;
                p.Go(0);p.playbackSpeed=1;p.loop=false;p.Play();
                for(int i=0;i<p.Cue.frames;i++){
                    if(i>0)p.Advance(1f/Score.FPS);
                    if(p.frame!=i)throw new Exception("Frame drift "+i+" / "+p.frame);
                    string line=Line(p);
                    if(line.Contains("NaN")||line.Contains("Infinity"))throw new Exception("Invalid pose "+i);
                    grid.WriteLine(line);
                    var st=p.stage;
                    if(verify)EditCheck(st.b,i,edits);
                    contact.WriteLine(st.ContactLine(i));
                    int slot=0;
                    foreach(var g in st.blades)edges.WriteLine(i+","+(slot++)+","+Vec(g.grip)+","+Vec(g.tip)+","+Vec(g.pommel));
                    bounds.WriteLine(i+","+st.ScreenBox());
                }
                p.Pause();
            }
            int peak=p.Cue.peak;
            p.Go(peak);string original=Line(p);
            p.Go(p.Cue.frames-1);p.Go(0);p.Go(peak);
            if(original!=Line(p))throw new Exception("Nonrepeatable frame");
            var selected=p.layers;
            float shift;
            try {
                p.layers=new Layers();p.Refresh();
                var baseline=p.stage.b;
                var delta=new V(.045f,.033f,-.019f);
                p.layers.adjustment=1;p.layers.offsetTime=peak/(float)Score.FPS;
                p.Refresh();
                if(!baseline.Equals(p.stage.b))throw new Exception("Zero setting changed pose");
                p.layers.handOffset=delta;p.Refresh();
                shift=(p.stage.b.palmR-baseline.palmR).magnitude;
                if(shift<.001f||shift>delta.magnitude+.0001f||!p.stage.b.palmL.Equals(baseline.palmL))
                    throw new Exception("Unexpected palm edit "+shift);
                p.layers.offsetTime+=1;p.Refresh();
                if(!baseline.Equals(p.stage.b))throw new Exception("Remote setting changed pose");
            } finally { p.layers=selected; }
            p.layers.white=true;p.Refresh();
            if(original!=Line(p))throw new Exception("Mode drift");
            p.layers.white=false;
            File.WriteAllText(F("probe.txt"),"play/scrub, angle, layers, pose offset m "+N(shift)+"\n"+original);
        }
        if(export||videos){
            Video(p,dest,w,false);Video(p,dest,w,true);
            if(File.ReadAllText(F("color.csv"))!=File.ReadAllText(F("white.csv"))||
                File.ReadAllText(F("color.csv"))!=File.ReadAllText(F("pose.csv")))throw new Exception("Pair mismatch");
        }
    }
    static void Video(C6Player p,string dest,int w,bool neutral){
        string mode=neutral?"white":"color";
        var file=Path.Combine(dest,mode+".part.mp4");
        var output=Path.Combine(dest,mode+".mp4");
        if(File.Exists(output))throw new IOException("Use a new revision folder");
        var cfg=new System.Diagnostics.ProcessStartInfo{
            FileName=Var("FFMPEG","ffmpeg"),
            Arguments=$"-loglevel error -nostdin -y -f rawvideo -pixel_format rgb24 -video_size {w}x{w*9/16} -framerate 30 -i pipe:0 -vf vflip -an -c:v libx264 -threads 3 -preset veryfast -g 30 -crf 16 -pix_fmt yuv420p -movflags +faststart \"{file}\"",
            UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true
        };
        p.layers.white=neutral;p.layers.bare=false;p.angle=Angle.Master;
        using(var csv=new StreamWriter(Path.Combine(dest,mode+".csv"),false,Encoding.UTF8))
        using(var take=new Take(p.stage.cam,w))
        using(var ff=System.Diagnostics.Process.Start(cfg)){
            csv.WriteLine(Header);
            using(var pipe=ff.StandardInput.BaseStream) {
                for(int i=0;i<p.Cue.frames;i++){
                    p.Go(i);
                    take.StreamTo(pipe);csv.WriteLine(Line(p));
                    if(i%180==0)Debug.Log($"C6 FRAME {p.Cue.key} {mode} {i}");
                }
            }
            if(!ff.WaitForExit(240000)||ff.ExitCode!=0)throw new IOException("ffmpeg "+mode);
        }
        File.Move(file,output);
    }
}
}
