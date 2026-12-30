using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering;
using System;
using System.IO;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Linq;

// 批模式导入实测网格，落盘后重开 Unity 场景，逐帧取相机验证结果。
public static class BuildTakes {
    static string Root, Out;
    static Shader pigment;
    static string Sha(string path){
        using(var crypto=SHA256.Create())using(var file=File.OpenRead(path)){
            return BitConverter.ToString(crypto.ComputeHash(file)).Replace("-","").ToLowerInvariant();
        }
    }
    static void Require(bool ok, string message){
        if(!ok)throw new InvalidDataException(message);
    }
    static string DirectoryFor(string path,string name){
        if(!AssetDatabase.IsValidFolder(path+"/"+name))AssetDatabase.CreateFolder(path,name);
        return path+"/"+name;
    }
    static T Register<T>(T obj,string key) where T:UnityEngine.Object {
        var old=AssetDatabase.LoadAssetAtPath<T>(key);
        if(old!=null){EditorUtility.CopySerialized(obj,old);EditorUtility.SetDirty(old);UnityEngine.Object.DestroyImmediate(obj);return old;}
        AssetDatabase.CreateAsset(obj,key);
        return obj;
    }
    static Mesh ReadMesh(BinaryReader bin,string title){
        int nv=bin.ReadInt32(), nf=bin.ReadInt32();
        Require(nv>0&&nf>0&&nv<2000000&&nf<2200000,"错误的几何长度 "+title);
        var pts=new Vector3[nv];var tris=new int[nf*3];
        for(int i=0;i<nv;i++)pts[i]=new Vector3(bin.ReadSingle(),bin.ReadSingle(),bin.ReadSingle());
        Buffer.BlockCopy(bin.ReadBytes(nf*12),0,tris,0,nf*12);
        var mesh=new Mesh{name=title,indexFormat=nv>=65535? IndexFormat.UInt32:IndexFormat.UInt16};
        mesh.vertices=pts;mesh.triangles=tris;mesh.RecalculateNormals();mesh.RecalculateBounds();
        return mesh;
    }
    static Material Tint(StagePart p,bool action,bool night){
        var mat=new Material(pigment){name=p.title};
        var color=new Color(p.color[0],p.color[1],p.color[2],1);
        if(QualitySettings.activeColorSpace==ColorSpace.Gamma)color=color.gamma;
        mat.SetVector("_Tint",(Vector4)color);
        mat.SetFloat("_Dynamic",action?1:0);
        mat.SetFloat("_Night",night?1:0);
        return mat;
    }
    static void MakeSite(string instance) {
        bool night=instance=="hill";
        string input=Path.Combine(Root,instance);
        string store=DirectoryFor("Assets/Models",instance);
        var library=JsonUtility.FromJson<StageData>(File.ReadAllText(Path.Combine(input,"library.json")));
        var baseParts=library.geometry.Concat(library.actors).ToArray();
        string binary=Path.Combine(input,"bodies.bytes");
        Require(Sha(binary)==library.bytesSha,"几何签名不符");
        int n=library.geometry.Length;
        var meshes=new Mesh[baseParts.Length];var mats=new Material[baseParts.Length];
        int triangles=0;
        using(var bin=new BinaryReader(File.OpenRead(binary))){
            for(int i=0;i<baseParts.Length;i++){
                string prefix=store+"/"+i.ToString("D3");
                meshes[i]=Register(ReadMesh(bin,baseParts[i].title),prefix+".asset");
                triangles+=(int)meshes[i].GetIndexCount(0)/3;
                mats[i]=Register(Tint(baseParts[i],i>=n,night),prefix+".mat");
            }
            Require(bin.BaseStream.Position==bin.BaseStream.Length,"网格尾巴");
        }
        AssetDatabase.SaveAssets();
        foreach(string folder in Directory.GetDirectories(input,"ep05_*").OrderBy(k=>k)){
            var take=JsonUtility.FromJson<SurveyTake>(File.ReadAllText(Path.Combine(folder,"camera.json")));
            Require(take.name==Path.GetFileName(folder)&&take.instance==instance&&take.project==library.source&&take.geometry==library.meshSource,"镜号或来源不符");
            string source="Assets/Motion/"+take.name+".bytes";
            Require(Sha(source)==take.motion && take.total==library.actors.Length,"运动数据未同步");
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var set=new GameObject("01 · "+instance+" / LOD1");
            var action=new GameObject("02 · 关节与道具 24 fps").AddComponent<MeasuredTake>();
            action.take=take;action.solids=new Transform[take.total];
            action.followClock=true;
            action.motion=AssetDatabase.LoadAssetAtPath<TextAsset>(source);
            Require(action.motion!=null,"未读取动作");
            for(int i=0;i<baseParts.Length;i++){
                var obj=new GameObject(baseParts[i].title);
                obj.transform.SetParent(i<n?set.transform:action.transform,false);
                obj.AddComponent<MeshFilter>().sharedMesh=meshes[i];
                obj.AddComponent<MeshRenderer>().sharedMaterial=mats[i];
                if(i>=n)action.solids[i-n]=obj.transform;
            }
            var cam=action.lens=new GameObject("03 · "+take.name).AddComponent<Camera>();
            cam.nearClipPlane=.026f;cam.farClipPlane=720f;
            cam.allowHDR=false;cam.allowMSAA=true;cam.useOcclusionCulling=false;
            cam.clearFlags=CameraClearFlags.SolidColor;
            cam.backgroundColor=night?new Color(.215f,.305f,.429f):new Color(.613f,.682f,.708f);
            action.Sample(0);
            scene=SceneManager.GetActiveScene();
            string name="Assets/Scenes/"+take.name+".unity";
            Require(EditorSceneManager.SaveScene(scene,name),"未能保存场景");
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var saved=EditorSceneManager.OpenScene(name,OpenSceneMode.Single);
            var player=saved.GetRootGameObjects().Select(o=>o.GetComponent<MeasuredTake>()).Single(o=>o!=null);
            Require(player.take.name==take.name&&player.solids.Length==take.total&&player.lens!=null,"重开后绑定丢失");
            var visible=saved.GetRootGameObjects().SelectMany(o=>o.GetComponentsInChildren<MeshRenderer>(true)).ToList();
            Require(visible.Count==baseParts.Length&&visible.All(o=>o.sharedMaterial!=null&&o.GetComponent<MeshFilter>().sharedMesh!=null),"缺件");
            Film(player,name,triangles);
        }
    }
    static void Film(MeasuredTake player,string scenePath,int triangles){
        var t=player.take;
        var cam=player.lens;
        int w=1280,h=720;
        var rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32){antiAliasing=2};
        var image=new Texture2D(w,h,TextureFormat.RGB24,false);
        Require(rt.Create(),"无法创建离屏缓冲");
        var old=RenderTexture.active;
        string dir=Path.Combine(Out,t.name);
        Directory.CreateDirectory(dir);
        var traces=new List<string>{"frame\tactive\tonScreenCentres\tcameraX\tcameraY\tcameraZ\tfovy\tsha256"};
        try{
            cam.targetTexture=rt;
            for(int i=0;i<t.count;i++){
                player.Sample(i);
                int active=0,inFrame=0;
                foreach(var tr in player.solids){
                    if(!tr.gameObject.activeSelf)continue;
                    active++;
                    Vector3 uv=cam.WorldToViewportPoint(tr.position);
                    if(uv.x>0&&uv.y>0&&uv.x<1&&uv.y<1&&uv.z>0)inFrame++;
                }
                Require(active>0,"替身全部消失");
                cam.Render();
                RenderTexture.active=rt;
                image.ReadPixels(new Rect(0,0,w,h),0,0,false);
                image.Apply(false,false);
                var file=Path.Combine(dir,i.ToString("D4")+".png");
                File.WriteAllBytes(file,image.EncodeToPNG());
                var p=cam.transform.position;
                traces.Add(FormattableString.Invariant($"{i}\t{active}\t{inFrame}\t{p.x:F6}\t{p.y:F6}\t{p.z:F6}\t{cam.fieldOfView:F6}\t{Sha(file)}"));
            }
        }finally{
            cam.targetTexture=null;
            RenderTexture.active=old;rt.Release();
            UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(image);
        }
        File.WriteAllLines(Path.Combine(dir,"trace.tsv"),traces);
        File.WriteAllLines(Path.Combine(dir,"export.txt"),new string[]{Application.unityVersion,SystemInfo.graphicsDeviceName,SystemInfo.graphicsDeviceType.ToString(),scenePath,Sha(scenePath),t.project,t.geometry,t.motion,t.count.ToString(),triangles.ToString()});
        Debug.Log("UNITY696 VERIFIED "+t.name+" "+t.count+" frames "+triangles+" tris");
    }
    public static void Export(){
        Root=Environment.GetEnvironmentVariable("HILL_SOURCES");
        Out=Environment.GetEnvironmentVariable("HILL_FRAMES");
        Require(!string.IsNullOrEmpty(Root)&&!string.IsNullOrEmpty(Out),"工作目录未指定");
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        DirectoryFor("Assets","Scenes");DirectoryFor("Assets","Models");
        Require(SystemInfo.graphicsDeviceType!=GraphicsDeviceType.Null,"运行需图形设备");
        pigment=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Measured.shader");
        Require(pigment!=null&&pigment.isSupported&&!ShaderUtil.ShaderHasError(pigment),"无法加载材质");
        MakeSite("hill");
        MakeSite("temple");
        AssetDatabase.SaveAssets();
        Debug.Log("UNITY696 DONE");
    }
}
