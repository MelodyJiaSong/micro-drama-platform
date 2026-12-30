using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.Rendering;
using System;
using System.IO;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {
    public const string Shelf="Assets/C1/LibraryC1";
    public static string Folder(int id)=>Shelf+"/k"+id;
    public static string Location(int id)=>Folder(id)+"/k"+id+".unity";
    static void Dir(string path){
        if(AssetDatabase.IsValidFolder(path))return;
        var parent=Path.GetDirectoryName(path).Replace('\\','/');Dir(parent);AssetDatabase.CreateFolder(parent,Path.GetFileName(path));
    }
    static void Track(AnimationClip clip,string field,params float[] pairs){
        var a=new AnimationCurve();
        if(pairs.Length%2!=0)throw new Exception("Unpaired keys in "+field);
        for(int j=0;j<pairs.Length;j+=2){
            int k=a.AddKey(pairs[j]/clip.frameRate,pairs[j+1]);
            if(k<0)throw new Exception("Duplicate frame: "+field+" / "+pairs[j]);
        }
        for(int j=0;j<a.length;j++){
            AnimationUtility.SetKeyLeftTangentMode(a,j,AnimationUtility.TangentMode.ClampedAuto);
            AnimationUtility.SetKeyRightTangentMode(a,j,AnimationUtility.TangentMode.ClampedAuto);
        }
        AnimationUtility.SetEditorCurve(clip,EditorCurveBinding.FloatCurve("",typeof(Cues),field),a);
    }
    static void Base(Score s,AnimationClip clip,bool defaultReaction=true){
        float r=s.release, h=s.home,p=s.impact, end=s.end;
        float w=s.ready;
        Track(clip,"travel",0,0,25,0,32,.57f,39,.91f,47,.96f,r,1,h-8,1,h-3,.53f,h+3,0,end,0);
        Track(clip,"rightStep",0,0,25,0,34,1, h-4,1,h+4,0,end,0);
        Track(clip,"leftStep",0,0,31,0,42,1,h-10,1,h-2,0,end,0);
        Track(clip,"rightLift",0,0,25,0,29,1,34,0,h-4,0,h,.7f,h+4,0,end,0);
        Track(clip,"leftLift",0,0,32,0,37,.76f,42,0,h-10,0,h-6,.58f,h-2,0,end,0);
        Track(clip,"gather",0,0,30,.04f,w,1,r-4,1,r+4,.12f,h-9,.12f,h,.04f,h+4,0,end,0);
        Track(clip,"send",0,0,r-10,0,r-6,.32f,r,1,r+4,.973f,p,.987f,h-7,.961f,h-2,.4f,h+3,0,end,0);
        Track(clip,"transfer",0,0,23,.09f,34,.28f,43,.08f,r-9,.16f,r+1,1,r+8,.88f,h-11,.84f,h+1,0,end,0);
        Track(clip,"turn",0,0,27,4,37,13,r-13,18,r-7,4,r,-22,r+6,-18,p,-17,h-9,-16,h+2,2,end,0);
        Track(clip,"bow",0,0,25,2,32,4,w+2,-2,r-8,-3,r+1,8.6f,r+8,6,p,6.6f,h-10,6,h+2,-.6f,end,0);
        Track(clip,"breath",0,-.4f,23,.1f,36,.67f,r-5,1,r+1,-.5f,p,-.21f,h-9,.21f,end,-.32f);
        Track(clip,"follow",0,0,32,-.48f,42,.26f,r-3,-.39f,r+5,.98f,r+17,-.11f,p+.04f,.32f,h-5,.16f,h+3,-.54f,end,0);
        Track(clip,"wind",0,0,w,.1f,r-3,.03f,r+9,.56f,p==70?p:p-1,.21f,p+7,.96f,h-5,.18f,end,0);
        if(defaultReaction)Track(clip,"reaction",0,0,p-.35f,0,p+2,.18f,p+5,.12f,p+9,.19f,p+13,.07f,s.settle+4,0,end,0);
        Track(clip,"wrist",0,0,r-7,.02f,r,.026f,r+4,-.011f,r+9,.005f,p,.001f,h-7,0,h-2,-.038f,end,0);
    }
    public static void Setup(int id,bool revise=false){
        if(File.Exists(Location(id))&&!revise)throw new InvalidOperationException("Scene already exists. Pass rebuild only for a deliberate revision.");
        Dir(Shelf);Dir(Folder(id));
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        string file=Folder(id)+"/k"+id;
        Score s=AssetDatabase.LoadAssetAtPath<Score>(file+".asset");
        if(!s){s=ScriptableObject.CreateInstance<Score>();AssetDatabase.CreateAsset(s,file+".asset");}
        var clip=AssetDatabase.LoadAssetAtPath<AnimationClip>(file+".anim");
        if(!clip){clip=new AnimationClip();AssetDatabase.CreateAsset(clip,file+".anim");}
        clip.ClearCurves();
        s.key=id;s.motion=clip;s.fps=50;clip.frameRate=50;
        if(id==1001){
            s.peak=103;s.home=149;s.frameCentre=new V(0,1.235f,0);s.verticalSpan=3.425f;s.heroCamera=new V(-2.88f,1.09f,-4.67f);s.heroAim=new V(.11f,1.294f,0);s.heroFov=35; s.beats=new int[]{7,30,43,60,66,83,90,93,103,110,116,123,127,140,146,156};
            s.captions=new string[]{"立定","向敌近身","抬手成势","指向与立剑同拍","翻刃","定斜","一影离开","掠肩","六格错位","第二组叠影","母影前送","末两影","单敌响应","仍指","收势","归位"};
            Base(s,clip);
            Track(clip,"reaction",0,0,124,0,126.5f,.40f,129,.087f,132,.20f,136,.045f,140,0,s.end,0);
        } else {Compose(id,s,clip);}
        s.referenceMark=s.mark;
        if(!s.beats?.Length.Equals(s.captions?.Length)??true)throw new Exception("Missing markers "+id);
        EditorUtility.SetDirty(s);EditorUtility.SetDirty(clip);
        string skyPath=Shelf+"/RehearsalSky.mat";
        Material sky=AssetDatabase.LoadAssetAtPath<Material>(skyPath);
        if(!sky){sky=new Material(Shader.Find("C1/Sky"));AssetDatabase.CreateAsset(sky,skyPath);}
        RenderSettings.skybox=sky;RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.31f,.38f,.44f);
        Light sun=new GameObject("North light").AddComponent<Light>();
        sun.type=LightType.Directional;sun.transform.rotation=Q.Euler(44,21,0);
        sun.intensity=1;sun.shadows=LightShadows.Soft;sun.shadowStrength=.87f;sun.shadowBias=.024f;sun.shadowNormalBias=.23f;
        sun.shadowCustomResolution=4096;RenderSettings.sun=sun;
        var stage=new GameObject("C1 • k"+id+" "+s.displayName).AddComponent<Studio>();
        stage.score=s;
        Variations(stage,s,file);
        Transform array=new GameObject("Cameras • all locked").transform;
        var names=Enum.GetNames(typeof(View));stage.cameras=new Camera[names.Length];
        for(int j=0;j<names.Length;j++){
            var cam=new GameObject((j+1).ToString("D2")+" "+names[j]).AddComponent<Camera>();
            cam.transform.SetParent(array);cam.enabled=j==0;if(j==0)cam.tag="MainCamera";
            stage.cameras[j]=cam;
        }
        stage.PlaceCameras();stage.frame=s.peak;
        EditorUtility.SetDirty(stage);AssetDatabase.SaveAssets();
        if(!EditorSceneManager.SaveScene(scene,Location(id)))throw new Exception("Scene save "+id);
        Debug.Log("[C1] Built "+id+" • "+clip.length+" s, "+AnimationUtility.GetCurveBindings(clip).Length+" channels");
    }
    static partial void Compose(int id,Score s,AnimationClip clip);
    public static void Configure(){
        if(!Application.isBatchMode)throw new Exception("Private project only");
        string parent=Directory.GetParent(Application.dataPath).Name;
        if(parent!="C1Motion")throw new Exception(parent);
        GraphicsSettings.defaultRenderPipeline=null;
        int previous=QualitySettings.GetQualityLevel();
        for(int i=0;i<QualitySettings.names.Length;i++){
            QualitySettings.SetQualityLevel(i,false);QualitySettings.renderPipeline=null;
            QualitySettings.shadows=ShadowQuality.All;QualitySettings.shadowResolution=ShadowResolution.VeryHigh;
            QualitySettings.shadowDistance=24;QualitySettings.shadowCascades=2;QualitySettings.antiAliasing=4;
        }
        QualitySettings.SetQualityLevel(previous,true);
        AssetDatabase.SaveAssets();
    }
}
}
