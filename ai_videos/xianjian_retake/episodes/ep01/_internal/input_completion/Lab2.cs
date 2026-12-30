using System;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.IO;
[Serializable] public class ViewRec {public string id,src,title;public string @out;}
[Serializable] public class LabList {public ViewRec[] rows;}
public static class Lab {
 static void Build(ViewRec r) {
  var output=r.@out+"/unity2.png";
  var folder="Assets/Matched/"+r.id;
  if(File.Exists(output)&&File.Exists(folder+"/Set.unity"))return;
  for(int n=0;n<240&&!File.Exists(r.@out+"/mesh.f32");n++)System.Threading.Thread.Sleep(500);
  var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  Directory.CreateDirectory(folder);
  var texPath=folder+"/master.png";
  File.Copy(r.src,texPath,true);
  AssetDatabase.ImportAsset(texPath,ImportAssetOptions.ForceSynchronousImport);
  var tex=AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
  if(!tex)throw new Exception(texPath);
  var mat=new Material(Shader.Find("Standard"));
  mat.name="Mineral";mat.mainTexture=tex;mat.SetFloat("_Glossiness",.08f);
  mat.EnableKeyword("_EMISSION");mat.SetTexture("_EmissionMap",tex);mat.SetColor("_EmissionColor",new Color(.72f,.72f,.72f));
  AssetDatabase.CreateAsset(mat,folder+"/Surface.mat");
  int w=321,h=181;
  var p=new Vector3[w*h];var uv=new Vector2[w*h];var tri=new int[(w-1)*(h-1)*6];
  int i=0;
  using(var input=new BinaryReader(File.OpenRead(r.@out+"/mesh.f32"))) {
   for(int y=0;y<h;y++) for(int x=0;x<w;x++){
    int n=y*w+x;float u=(float)x/(w-1),v=1f-(float)y/(h-1),z=input.ReadSingle();
    uv[n]=new Vector2(u,v);p[n]=new Vector3((u-.5f)*1.44f*z,(v-.5f)*.81f*z,z);
    if(x>0 && y>0){
     tri[i++]=n-w-1;tri[i++]=n-w;tri[i++]=n;
     tri[i++]=n-w-1;tri[i++]=n;tri[i++]=n-1;
    }
   }
  }
  var mesh=new Mesh(){name="Estimated visible surfaces",vertices=p,uv=uv,triangles=tri};
  mesh.RecalculateNormals();mesh.RecalculateBounds();
  AssetDatabase.CreateAsset(mesh,folder+"/Surface.asset");
  var ob=new GameObject(r.title);ob.AddComponent<MeshFilter>().sharedMesh=mesh;ob.AddComponent<MeshRenderer>().sharedMaterial=mat;
  RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;RenderSettings.ambientLight=new Color(.18f,.21f,.25f);
  var light=new GameObject("Soft key").AddComponent<Light>();light.type=LightType.Directional;light.intensity=.34f;
  light.transform.rotation=Quaternion.Euler(27,29,0);
  var cam=new GameObject("Comparison").AddComponent<Camera>();cam.transform.position=new Vector3(.18f,.025f,.20f);
  cam.transform.LookAt(new Vector3(0,0,8));cam.fieldOfView=2f*Mathf.Atan(.375f)*Mathf.Rad2Deg;
  cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=new Color(.07f,.08f,.09f);
  EditorSceneManager.SaveScene(scene,folder+"/Set.unity");
  var rt=RenderTexture.GetTemporary(1280,720,24);var prior=RenderTexture.active;
  cam.targetTexture=rt;cam.Render();RenderTexture.active=rt;
  var rgb=new Texture2D(1280,720,TextureFormat.RGB24,false);
  rgb.ReadPixels(new Rect(0,0,1280,720),0,0);rgb.Apply();
  File.WriteAllBytes(output,rgb.EncodeToPNG());RenderTexture.active=prior;cam.targetTexture=null;
  RenderTexture.ReleaseTemporary(rt);UnityEngine.Object.DestroyImmediate(rgb);
  Debug.Log("LAB_OK "+r.id);
 }
 public static void All(){
  Debug.Log("GPU "+SystemInfo.graphicsDeviceName);
  var list=JsonUtility.FromJson<LabList>(File.ReadAllText("grid.json"));
  foreach(var r in list.rows)Build(r);
  AssetDatabase.SaveAssets();
 }
}
