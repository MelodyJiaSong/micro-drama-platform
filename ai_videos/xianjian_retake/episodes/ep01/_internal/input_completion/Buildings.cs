using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.IO;
using System.Collections.Generic;
public class Buildings{
 public static void Build(){
 foreach(string id in new[]{"shuiyue","yuhang"}){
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
 mat.SetFloat("_Glossiness",.22f);
 AssetDatabase.CreateAsset(mat,dir+n+".mat");mats.Add(n,mat);
 }
 r.sharedMaterial=mats[n];PrefabUtility.RecordPrefabInstancePropertyModifications(r);
 }
 var cams=ob.GetComponentsInChildren<Camera>(true);
 RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;RenderSettings.ambientLight=new Color(.83f,.86f,.91f);
 var l=new GameObject("Skylight").AddComponent<Light>();l.type=LightType.Directional;l.intensity=1.04f;l.transform.rotation=Quaternion.Euler(51,33,0);
 foreach(var c in cams){
 c.enabled=c.name==(id=="shuiyue"?"palace":"hall");c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=new Color(.55f,.68f,.76f);
 PrefabUtility.RecordPrefabInstancePropertyModifications(c);
 Debug.Log("BUILD_CAM "+c.name+" "+c.transform.position+" "+c.transform.forward);
 }
 if(cams.Length!=(id=="shuiyue"?13:11))throw new System.Exception("camera count "+cams.Length);
 EditorSceneManager.SaveScene(scene,dir+id+".unity");
 Debug.Log("BUILD_OK "+id+" "+ob.GetComponentsInChildren<MeshRenderer>().Length);
 }
 AssetDatabase.SaveAssets();
 }
}
