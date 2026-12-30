using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.IO;
using System.Collections.Generic;
public class Buildings{
 public static void Build(){
 var entries=new List<EditorBuildSettingsScene>();
 foreach(string id in new[]{"shuiyue","yuhang"}){
 if(!File.Exists("Assets/"+id+"/"+id+".fbx"))continue;
 var dict=new Dictionary<string,string>();
 foreach(string row in File.ReadAllLines(id+".txt")){var bits=row.Split(' ');dict[bits[0]]=bits[1];}
 var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
 string dir="Assets/"+id+"/",file=dir+id+".fbx";
 var importer=(ModelImporter)AssetImporter.GetAtPath(file);
 importer.importCameras=true;importer.materialImportMode=ModelImporterMaterialImportMode.ImportStandard;importer.SaveAndReimport();
 var ob=(GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(file));
 var mats=new Dictionary<string,Material>();
 var colors=new Dictionary<string,string>{{"stone","#476367"},{"edge","#769394"},{"shadow","#304548"},{"tile","#394952"},{"sand","#af9680"},{"oak","#693b25"},{"beam","#44251c"},{"wood","#935739"},{"cream","#e4d7ba"},{"wax","#be4624"},{"red","#781725"},{"gold","#bc894f"},{"patina","#49685c"},{"bronze","#846043"},{"white","#d8caba"},{"water","#35716e"},{"fire","#ffd690"},{"paper","#ffda9c"},{"blue","#486380"}};
 foreach(var r in ob.GetComponentsInChildren<MeshRenderer>()){
 var n=r.sharedMaterial.name;
 if(!mats.ContainsKey(n)){
 var mat=new Material(Shader.Find("Standard"));
 Color col;if(colors.ContainsKey(n)&&ColorUtility.TryParseHtmlString(colors[n],out col))mat.color=col;else mat.color=r.sharedMaterial.color;
 mat.SetFloat("_Glossiness",.19f);
 if(dict.ContainsKey(n)){
  var tx=AssetDatabase.LoadAssetAtPath<Texture2D>(dir+"Maps/"+dict[n]+".png");
  if(!tx)throw new System.Exception(n);
  mat.mainTexture=tx;mat.color=Color.white;
  mat.globalIlluminationFlags=MaterialGlobalIlluminationFlags.RealtimeIndirectEmission;
  mat.SetTexture("_EmissionMap",tx);mat.SetColor("_EmissionColor",Color.white*.23f);mat.EnableKeyword("_EMISSION");
  Debug.Log("MAP "+n+" "+tx.name);
 }
 if(n=="fire"||n=="paper"){
  mat.globalIlluminationFlags=MaterialGlobalIlluminationFlags.RealtimeIndirectEmission;
  mat.SetColor("_EmissionColor",mat.color*1.7f);mat.EnableKeyword("_EMISSION");
 }
 var existing=AssetDatabase.LoadAssetAtPath<Material>(dir+n+".mat");
 if(existing){EditorUtility.CopySerialized(mat,existing);mat=existing;mat.name=n;}
 else AssetDatabase.CreateAsset(mat,dir+n+".mat");mats.Add(n,mat);
 }
 r.sharedMaterial=mats[n];PrefabUtility.RecordPrefabInstancePropertyModifications(r);
 }
 var cams=ob.GetComponentsInChildren<Camera>(true);
 RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;RenderSettings.ambientLight=new Color(.54f,.57f,.61f);
 var l=new GameObject("Skylight").AddComponent<Light>();l.type=LightType.Directional;l.intensity=.51f;l.transform.rotation=Quaternion.Euler(51,33,0);
 for(int i=0;i<4;i++){
 var source=new GameObject("Practical "+i).AddComponent<Light>();source.type=LightType.Point;
 source.transform.position=new Vector3(i%2==0?-2.8f:2.8f,id=="shuiyue"?3.9f:2.7f,i<2?-2.3f:2.3f);
 source.range=6;source.shadows=LightShadows.Soft;source.intensity=.7f;source.color=new Color(1,.81f,.61f);
 }
 foreach(var c in cams){
 c.enabled=c.name==(id=="shuiyue"?"palace":"hall");float focal=c.focalLength;c.usePhysicalProperties=false;c.fieldOfView=2*Mathf.Atan(10.125f/focal)*Mathf.Rad2Deg;c.nearClipPlane=.03f;c.farClipPlane=300;c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=new Color(.55f,.68f,.76f);
 PrefabUtility.RecordPrefabInstancePropertyModifications(c);
 Debug.Log("BUILD_CAM "+c.name+" "+c.transform.position+" "+c.transform.forward);
 }
 if(cams.Length!=(id=="shuiyue"?13:11))throw new System.Exception("camera count "+cams.Length);
 EditorSceneManager.SaveScene(scene,dir+id+".unity");
 entries.Add(new EditorBuildSettingsScene(dir+id+".unity",true));

 Debug.Log("BUILD_OK "+id+" "+ob.GetComponentsInChildren<MeshRenderer>().Length);
 }
 EditorBuildSettings.scenes=entries.ToArray();AssetDatabase.SaveAssets();
 foreach(var entry in entries)Verify(entry.path);
 }
 static void Verify(string path){
 var scene=EditorSceneManager.OpenScene(path);
 foreach(var root in scene.GetRootGameObjects()){
 foreach(var c in root.GetComponentsInChildren<Camera>(true)){
 if(c.name!="palace"&&c.name!="hall"&&c.name!="inn"&&c.name!="palacereverse"&&c.name!="hallway"&&c.name!="loft"&&c.name!="palaceincense")continue;
 var rt=RenderTexture.GetTemporary(1280,720,24);var prior=RenderTexture.active;
 c.targetTexture=rt;c.Render();RenderTexture.active=rt;
 var tex=new Texture2D(1280,720,TextureFormat.RGB24,false);
 tex.ReadPixels(new Rect(0,0,1280,720),0,0);tex.Apply();
 File.WriteAllBytes(c.name+".png",tex.EncodeToPNG());RenderTexture.active=prior;c.targetTexture=null;
 RenderTexture.ReleaseTemporary(rt);Object.DestroyImmediate(tex);Debug.Log("VERIFIED "+c.name+" "+c.fieldOfView);
 }
 }
 }
}
