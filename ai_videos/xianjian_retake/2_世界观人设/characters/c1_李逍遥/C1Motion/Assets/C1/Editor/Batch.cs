using System;
using System.IO;
using System.Text;
using System.Globalization;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using static C1.Workshop;
using Object=UnityEngine.Object;
using V=UnityEngine.Vector3;
namespace C1.Ed {
public static partial class Batch {
    static string root;
    static string[] args;
    static string Opt(string key,string other="") {
        for(int j=0;j<args.Length-1;j++)if(args[j]=="-"+key)return args[j+1];
        return other;
    }
    static int Int(string key,int fallback)=>int.Parse(Opt(key,fallback.ToString()));
    static bool Has(string key)=>Array.IndexOf(args,"-"+key)>=0;
    static string Home=>Path.GetFullPath(Path.Combine(Application.dataPath,"../../_internal/performance"));
    public static void Run(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        args=Environment.GetCommandLineArgs();
        string job=Opt("c1","test");
        root=Path.GetFullPath(Path.Combine(Home,"renders",Opt("rev","test")));
        if(!root.StartsWith(Path.Combine(Home,"renders")+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase))throw new Exception("Wrong output");
        Author.Branch=Opt("variant","");
        if(job=="create"||job=="rebuild"||job=="init")Author.Configure();
        Debug.Log("[C1] run "+job+" / "+SystemInfo.graphicsDeviceName+" / "+GraphicsSettings.currentRenderPipeline+" / "+Application.unityVersion);
        foreach(var v in Opt("ids","1001").Split(',')){
            int id=int.Parse(v);
            if(job=="create"||job=="rebuild"||job=="init")Author.Setup(id,job=="rebuild");
            if(job=="init")continue;
            EditorSceneManager.OpenScene(Author.Location(id));
            var stage=Object.FindFirstObjectByType<Studio>();
            stage.Build();
            var score=stage.score;
            string output=Path.Combine(root,"k"+id);
            Directory.CreateDirectory(output);
            if(Has("resetCam"))stage.PlaceCameras();
            if(!stage.Ready||!score||score.key!=id)throw new Exception("Mismatched scene");
            if(Has("produce")||job=="export"||job=="still"||job=="video"||job=="check"){Delivery(stage,output,Opt("produce",job));}
            else {
                string[] views=Opt("view","Wide,ThreeQuarter,Hero").Split(',');
                foreach(string tag in views) {
                    stage.view=(View)Enum.Parse(typeof(View),tag);
                    stage.pass=(Version)Enum.Parse(typeof(Version),Opt("layer","Composite"));
                    foreach(string num in Opt("f",score.peak.ToString()).Split(',')){
                        int t=int.Parse(num);stage.Evaluate(t);
                        string p=Path.Combine(output,tag+"_"+t+".png");
                        Shot(stage.Lens,p,Int("width",1120));
                        Debug.Log("[C1] "+id+" "+tag+" at "+t+": "+stage.actor.Point.ToString("F3")+" gather "+stage.cues.gather+" send "+stage.cues.send+" leg deficit "+stage.actor.LegError+" arm limit "+stage.actor.ReachError);
                    }
                }
            }
            stage.ResetStage();
            Debug.Log("[C1] finished k"+id);
        }
    }
    static partial void Delivery(Studio stage,string output,string job);
    sealed class Buffer : IDisposable {
        public RenderTexture rt;
        public Texture2D img;
        public int width,height;
        public Buffer(int x,int samples=4){
            width=x;height=x*9/16;
            rt=new RenderTexture(width,height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            rt.antiAliasing=samples;rt.Create();
            img=new Texture2D(width,height,TextureFormat.RGB24,false,false);
        }
        public Texture2D Get(Camera cam){
            var active=RenderTexture.active;var last=cam.targetTexture;
            try{
                cam.targetTexture=rt;
                cam.aspect=(float)width/height;
                cam.Render();RenderTexture.active=rt;
                img.ReadPixels(new Rect(0,0,width,height),0,0,false);
                return img;
            }finally{RenderTexture.active=active;cam.targetTexture=last;}
        }
        public void Dispose(){rt.Release();Object.DestroyImmediate(rt);Object.DestroyImmediate(img);}
    }
    static void Shot(Camera cam,string p,int width=1920){
        using(var buf=new Buffer(width))File.WriteAllBytes(p,buf.Get(cam).EncodeToPNG());
    }
}
}