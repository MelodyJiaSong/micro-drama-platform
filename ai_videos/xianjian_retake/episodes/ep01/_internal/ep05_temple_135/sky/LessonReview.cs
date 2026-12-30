using System;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEditor;
using UnityEditor.SceneManagement;
using V=UnityEngine.Vector3;
namespace TempleProduction {
 // An editor-only viewer over the same time, actor and camera functions as Capture.
 public class LessonReview : EditorWindow {
    static readonly int[] Mark={1,24,62,98,117,147,176,204,211,225,244,273,285,338,348,360,365,380,392,401,435,449,474,482,519,540,549,561,588,621,623,632,633,642,644,653,660,687};
    static readonly string[] Label={"001  离坪二十七米","024  越过屋脊","062  旋身见月","098  俯冲","117  快转","147  双脚承重","176  提壶","204  壶仍在左手","211  壶已离手","225  酒壶停住","244  发髻上方出剑","273  左侧倒悬","285  近侧入轨","338  第二次横过","348  右手接剑","360  第一斩向左前","365  翻腕再举","380  第二斩向右前","392  剑尖向天","401  十六剑展开","435  阵形留读","449  上聚","474  右上第一剑","482  落剑推进","519  二十处落点","540  转身腾空","549  剑群内聚","561  身下一剑","588  悬于剑上","621  翻身剑走左侧","623  冲天","632  人剑分离","633  空天","642  无剑","644  末剑下返","653  剑止髻上","660  空手","687  吐气收势"};
    [SerializeField] int frame=1;
    static readonly int[] Lift={1,21,45,57,63,75,80,86,95};
    static readonly string[] Kick={"001  庙阶外","021  提踵","045  转身","057  移步","063  压实","075  蓄力","080  离地","086  仰拍","095  入夜"};
    [SerializeField] int shot=1;
    int Last=>shot==0?96:720;
    float Prime=>shot==0?43:28;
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
       root=new GameObject("S58 • 1–"+Last){hideFlags=HideFlags.DontSave};
       rig=new TempleRig(root.transform,clay,shot==0?"ep05_s6_st4a":"ep05_s6_st5");
       rt=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32){antiAliasing=4,hideFlags=HideFlags.DontSave};
       rt.Create();rig.Lens.targetTexture=rt;rig.Lens.aspect=16f/9;
       Render();
    }
    void Tick(){
       if(!play||!root||rig==null||EditorApplication.isPlayingOrWillChangePlaymode)return;
       double elapsed=(EditorApplication.timeSinceStartup-epoch)*24*velocity;
       var next=Mathf.Min(Last,initial+(int)elapsed);
       if(next!=frame){frame=next;Render();}
       if(frame==Last)play=false;
    }
    void Render(){
       rig.Rise(frame-1);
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
       int selected=GUILayout.Toolbar(shot,new []{"01    ·    足尖离地      4 秒","02    ·    凌空传剑      30 秒"});
       if(shot!=selected) {
          shot=selected;frame=1;focal=Prime;dolly=focus=V.zero;velocity=1;
          if(root)Load(false);
       }
       if(!root||rig==null){
          EditorGUILayout.HelpBox("请在这个独立工程内预演。载入会新建空场景。动作和相机取自脚本，关闭窗口会释放临时网格。",MessageType.Info);
          if(GUILayout.Button("载入山神庙和酒剑仙独演",GUILayout.Height(36)))Load(true);
          return;
       }
       var ev=Event.current;
       if(ev.type==EventType.KeyDown&&(ev.keyCode==KeyCode.LeftArrow||ev.keyCode==KeyCode.RightArrow)){
          play=false;frame=Mathf.Clamp(frame+(ev.keyCode==KeyCode.LeftArrow?-1:1),1,Last);Render();ev.Use();
       }
       EditorGUILayout.BeginHorizontal();
       GUILayout.Label($"EP 05     /     S58        {frame:D3}   /   {Last}         {(frame-1)/24f:00.000} s       ·       U{rig.rigFrame:0.0}       ·       {rig.stage.blades.Count} 剑");
       if(GUILayout.Button(clay?"看彩色":"看白模",GUILayout.Width(80))){clay=!clay;Load(false);}
       EditorGUILayout.EndHorizontal();
       var zone=GUILayoutUtility.GetRect(position.width-12,Mathf.Max(210,position.height-208));
       EditorGUI.DrawRect(zone,new Color(.035f,.043f,.065f));
       GUI.DrawTexture(zone,rt,ScaleMode.ScaleToFit,false);
       EditorGUILayout.BeginHorizontal();
       if(GUILayout.Button(play?"暂停":"播放",GUILayout.Width(68))){
          play=!play;if(play){if(frame==Last)frame=1;initial=frame;epoch=EditorApplication.timeSinceStartup;}
       }
       EditorGUI.BeginChangeCheck();
       frame=EditorGUILayout.IntSlider(frame,1,Last);
       var marks=shot==0?Lift:Mark;
       int choice=EditorGUILayout.Popup(Array.IndexOf(marks,frame),shot==0?Kick:Label,GUILayout.Width(154));
       if(EditorGUI.EndChangeCheck()){
          play=false;if(choice>=0)frame=marks[choice];Render();
       }
       EditorGUILayout.EndHorizontal();
       EditorGUI.BeginChangeCheck();
       velocity=EditorGUILayout.Slider("播放倍速",velocity,.05f,1.5f);
       focal=EditorGUILayout.Slider("焦距 mm",focal,18,80);
       dolly=EditorGUILayout.Vector3Field("机位偏移 m",dolly);
       focus=EditorGUILayout.Vector3Field("视轴目标偏移 m",focus);
       if(GUILayout.Button("恢复本版机位与速度")){dolly=focus=V.zero;focal=Prime;velocity=1;play=false;Render();}
       if(EditorGUI.EndChangeCheck()){play=false;Render();}
    }
 }
}
