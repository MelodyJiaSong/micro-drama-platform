using System;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEditor;
using UnityEditor.SceneManagement;
using V=UnityEngine.Vector3;
namespace TempleProduction {
 // An editor-only viewer over the same time, actor and camera functions as Capture.
 public class LessonReview : EditorWindow {
    static readonly int[] Mark={117,147,176,204,210,225,243,273,285,338,348,360,365,380,392,401,435,449,474,482,519,540,549,561,588,621,623,632,633,642,644,653,660,687};
    static readonly string[] Label={"117  旋降","147  双脚承重","176  提壶","204  壶仍在左手","210  壶已离手","225  酒壶停住","243  发髻上方出剑","273  左侧倒悬","285  近侧入轨","338  第二次横过","348  右手接剑","360  第一斩向左前","365  翻腕再举","380  第二斩向右前","392  剑尖向天","401  十六剑展开","435  阵形留读","449  上聚","474  右上第一剑","482  落剑推进","519  二十处落点","540  转身腾空","549  剑群内聚","561  身下一剑","588  悬于剑上","621  翻身剑走左侧","623  冲天","632  人剑分离","633  空天","642  无剑","644  末剑下返","653  剑止髻上","660  空手","687  吐气收势"};
    [SerializeField] int frame=1;
    [SerializeField] bool clay;
    [SerializeField] float velocity=1f;
    [SerializeField] V dolly, focus;
    [SerializeField] float focal=28;
    [NonSerialized] TempleRig rig;
    [NonSerialized] RenderTexture rt;
    [NonSerialized] GameObject root;
    [NonSerialized] bool play;
    double epoch;
    int initial;
    [MenuItem("EP05/御剑术  ·  S58")]
    static void Open(){
       var w=GetWindow<LessonReview>("S58   御剑术");
       w.minSize=new Vector2(640,510);w.Show();
    }
    void OnEnable(){EditorApplication.update+=Tick;EditorSceneManager.sceneClosing+=Closing;}
    void OnDisable(){EditorApplication.update-=Tick;EditorSceneManager.sceneClosing-=Closing;Dispose();}
    void Closing(Scene s,bool removed){if(root && s==root.scene)Dispose();}
    void Dispose(){
       play=false;
       if(rig!=null){
           if(rig.Lens)rig.Lens.targetTexture=null;
           if(root)rig.Dispose();
           rig=null;
       }
       if(root)DestroyImmediate(root);
       if(rt){rt.Release();DestroyImmediate(rt);}
       root=null;rt=null;
    }
    void Load(bool empty){
       Dispose();
       if(empty){
          if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
          EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
       }
       root=new GameObject("S58 • 1–720"){hideFlags=HideFlags.DontSave};
       rig=new TempleRig(root.transform,clay);
       rt=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32){antiAliasing=4,hideFlags=HideFlags.DontSave};
       rt.Create();rig.Lens.targetTexture=rt;rig.Lens.aspect=16f/9;
       Render();
    }
    void Tick(){
       if(!play||!root||rig==null||EditorApplication.isPlayingOrWillChangePlaymode)return;
       double elapsed=(EditorApplication.timeSinceStartup-epoch)*24*velocity;
       var next=Mathf.Min(720,initial+(int)elapsed);
       if(next!=frame){frame=next;Render();}
       if(frame==720)play=false;
    }
    void Render(){
       rig.Pose(frame-1);
       var cam=rig.Lens;
       cam.transform.position+=dolly;
       cam.transform.LookAt(rig.Aim+focus,V.up);
       cam.fieldOfView=2*Mathf.Atan(36f*9f/16f/(2*focal))*Mathf.Rad2Deg;
       cam.Render();SceneView.RepaintAll();Repaint();
    }
    void OnGUI() {
       EditorGUILayout.Space(8);
       if(EditorApplication.isPlayingOrWillChangePlaymode){
          EditorGUILayout.HelpBox("退出播放模式即可在编辑器里预演。",MessageType.Info);return;
       }
       if(!root||rig==null){
          EditorGUILayout.HelpBox("请在这个独立工程内预演。载入会新建空场景。动作和相机取自脚本，关闭窗口会释放临时网格。",MessageType.Info);
          if(GUILayout.Button("载入山神庙与二人联演",GUILayout.Height(36)))Load(true);
          return;
       }
       var ev=Event.current;
       if(ev.type==EventType.KeyDown&&(ev.keyCode==KeyCode.LeftArrow||ev.keyCode==KeyCode.RightArrow)){
          play=false;frame=Mathf.Clamp(frame+(ev.keyCode==KeyCode.LeftArrow?-1:1),1,720);Render();ev.Use();
       }
       EditorGUILayout.BeginHorizontal();
       GUILayout.Label($"EP 05     /     S58        {frame:D3}   /   720         {(frame-1)/24f:00.000} s       ·       U{rig.rigFrame:0.0}       ·       {rig.stage.blades.Count} 剑");
       if(GUILayout.Button(clay?"看彩色":"看白模",GUILayout.Width(80))){clay=!clay;Load(false);}
       EditorGUILayout.EndHorizontal();
       var zone=GUILayoutUtility.GetRect(position.width-12,Mathf.Max(210,position.height-185));
       EditorGUI.DrawRect(zone,new Color(.035f,.043f,.065f));
       GUI.DrawTexture(zone,rt,ScaleMode.ScaleToFit,false);
       EditorGUILayout.BeginHorizontal();
       if(GUILayout.Button(play?"暂停":"播放",GUILayout.Width(68))){
          play=!play;if(play){if(frame==720)frame=1;initial=frame;epoch=EditorApplication.timeSinceStartup;}
       }
       EditorGUI.BeginChangeCheck();
       frame=EditorGUILayout.IntSlider(frame,1,720);
       int choice=EditorGUILayout.Popup(Array.IndexOf(Mark,frame),Label,GUILayout.Width(154));
       if(EditorGUI.EndChangeCheck()){
          play=false;if(choice>=0)frame=Mark[choice];Render();
       }
       EditorGUILayout.EndHorizontal();
       EditorGUI.BeginChangeCheck();
       velocity=EditorGUILayout.Slider("播放倍速",velocity,.05f,1.5f);
       focal=EditorGUILayout.Slider("焦距 mm",focal,18,80);
       dolly=EditorGUILayout.Vector3Field("机位偏移 m",dolly);
       focus=EditorGUILayout.Vector3Field("视轴目标偏移 m",focus);
       if(GUILayout.Button("恢复本版机位与速度")){dolly=focus=V.zero;focal=28;velocity=1;play=false;Render();}
       if(EditorGUI.EndChangeCheck()){play=false;Render();}
    }
 }
}
