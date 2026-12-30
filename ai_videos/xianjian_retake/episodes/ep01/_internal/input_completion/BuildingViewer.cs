using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;
using System.Linq;
using System.IO;

public class BuildingViewer : EditorWindow {
 static string PathFor(string id) => "Assets/"+id+"/"+id+".unity";
 static bool Exists(string id)=>File.Exists(PathFor(id));
 [InitializeOnLoadMethod] static void Init(){
  if(Application.isBatchMode)return;
  EditorApplication.delayCall+=()=>{
   if(EditorApplication.isPlayingOrWillChangePlaymode||SessionState.GetBool("BuildingViewerInit2",false))return;
   if(!Exists("shuiyue")&&!Exists("yuhang"))return;
   SessionState.SetBool("BuildingViewerInit2",true);
   ShowViewer();
  };
 }
 [MenuItem("看景/打开建筑预览")]
 public static void ShowViewer(){
  var w=GetWindow<BuildingViewer>("建筑预览");
  w.minSize=new Vector2(570,350);
  var scene=SceneManager.GetActiveScene();
  if(scene.path==""&&!scene.isDirty&&SceneManager.sceneCount==1&&scene.rootCount<=2)w.Load(Exists("shuiyue")?"shuiyue":"yuhang");
  else w.SelectCurrent();
  w.Show();w.Focus();w.Repaint();
 }
 Camera cam;
 RenderTexture rt;
 string active;
 void Load(string id){
  if(!Exists(id)||EditorApplication.isPlayingOrWillChangePlaymode)return;
  if(SceneManager.GetActiveScene().path!=PathFor(id)){
   if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
   EditorSceneManager.OpenScene(PathFor(id));
  }
  SelectCurrent();
 }
 Camera[] Cameras()=> !SceneManager.GetActiveScene().isLoaded?System.Array.Empty<Camera>():SceneManager.GetActiveScene().GetRootGameObjects().SelectMany(o=>o.GetComponentsInChildren<Camera>(true)).OrderBy(c=>c.name).ToArray();
 void SelectCurrent(){
  active=SceneManager.GetActiveScene().path;
  var all=Cameras();cam=all.FirstOrDefault(c=>c.enabled)??all.FirstOrDefault();Repaint();
 }
 void OnDisable(){if(rt){rt.Release();DestroyImmediate(rt);}}
 void OnGUI(){
  var current=SceneManager.GetActiveScene();
  if(!current.IsValid()||!current.isLoaded)return;
  using(new EditorGUILayout.HorizontalScope(EditorStyles.toolbar)){
   if(Exists("shuiyue")&&GUILayout.Button("水月宫",EditorStyles.toolbarButton))Load("shuiyue");
   if(Exists("yuhang")&&GUILayout.Button("余杭客栈",EditorStyles.toolbarButton))Load("yuhang");
   if(!cam||active!=SceneManager.GetActiveScene().path)SelectCurrent();
   var all=Cameras();
   if(cam&&all.Length>0){
    int i=System.Array.IndexOf(all,cam);
    int j=EditorGUILayout.Popup(i,all.Select(c=>c.name).ToArray(),GUILayout.Width(165));
    if(j>=0&&j<all.Length)cam=all[j];
    if(GUILayout.Button("定位到场景视图",EditorStyles.toolbarButton)){
     var v=GetWindow<SceneView>();v.in2DMode=false;
     v.orthographic=false;v.LookAtDirect(cam.transform.position+cam.transform.forward*4,cam.transform.rotation,2f);
     v.Focus();
    }
   }
  }
  if(!cam){EditorGUILayout.HelpBox("请选择上方建筑。",MessageType.Info);return;}
  if(Event.current.type!=EventType.Repaint)return;
  if(!rt)rt=new RenderTexture(1440,810,24);
  var prev=cam.targetTexture;var old=RenderTexture.active;
  try{cam.targetTexture=rt;cam.Render();}finally{cam.targetTexture=prev;RenderTexture.active=old;}
  GUI.DrawTexture(new Rect(0,23,position.width,position.height-23),rt,ScaleMode.ScaleToFit,false);
 }
}
