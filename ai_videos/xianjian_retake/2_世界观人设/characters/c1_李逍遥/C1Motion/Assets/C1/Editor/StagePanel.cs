using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System;
using System.IO;
namespace C1.Ed {
[CustomEditor(typeof(Studio))]
public class StagePanel:Editor {
    bool running;double last;
    void OnEnable(){EditorApplication.update+=Tick;last=EditorApplication.timeSinceStartup;}
    void OnDisable(){EditorApplication.update-=Tick;}
    void Tick(){
        var s=target as Studio;
        if(!s||!s.score||Application.isPlaying||!running)return;
        double now=EditorApplication.timeSinceStartup;
        float f=s.frame+(float)(now-last)*s.score.fps*s.speed*s.join.tempo;last=now;
        s.Evaluate(s.join.First(s.score)+Mathf.Repeat(f-s.join.First(s.score),s.join.Last(s.score)-s.join.First(s.score)+1));
        EditorApplication.QueuePlayerLoopUpdate();SceneView.RepaintAll();Repaint();
    }
    void Frame(Studio s,float f){
        running=false;
        s.Evaluate(f);EditorApplication.QueuePlayerLoopUpdate();SceneView.RepaintAll();Repaint();
    }
    public override void OnInspectorGUI(){
        var s=target as Studio;
        if(!s.score){DrawDefaultInspector();return;}
        if(s.variants!=null&&s.variants.Length>1){
            int ix=Array.IndexOf(s.variants,s.score);
            var labels=Array.ConvertAll(s.variants,x=>x?x.sourceTake+" · "+(String.IsNullOrEmpty(x.variant)?"main":x.variant):"Missing");
            int next=EditorGUILayout.Popup("同工程条件",ix,labels);
            if(next!=ix&&next>=0){running=false;s.SelectScore(next);EditorApplication.QueuePlayerLoopUpdate();}
        }
        var a=s.score;
        EditorGUILayout.LabelField("李逍遥    /    "+a.displayName,EditorStyles.boldLabel);
        EditorGUILayout.LabelField("X48B-01    替身预演    •    "+a.fps+" fps    •    "+a.sourceTake);
        EditorGUILayout.HelpBox("在 Game 中看选定机位。更改动作曲线后点重采样。工程帧 F0 对应 "+a.originMs+" ms。",MessageType.None);
        EditorGUILayout.BeginHorizontal();
        if(GUILayout.Button("◀︎"))Frame(s,s.frame-1);
        if(GUILayout.Button(running?"暂停":"播放")){running=!running;last=EditorApplication.timeSinceStartup;}
        if(GUILayout.Button("▶︎"))Frame(s,s.frame+1);
        if(GUILayout.Button("原速"))s.speed=1;
        if(GUILayout.Button("慢放"))s.speed=.25f;
        EditorGUILayout.EndHorizontal();
        EditorGUI.BeginChangeCheck();
        int n=EditorGUILayout.IntSlider("帧",Mathf.RoundToInt(s.frame),0,a.end);
        if(EditorGUI.EndChangeCheck())Frame(s,n);
        EditorGUILayout.LabelField("原片时钟  "+((a.originMs*.001f+s.frame/a.fps).ToString("F3"))+" s");
        if(a.beats!=null&&a.captions!=null)for(int j=0;j<a.beats.Length;j+=2){
            EditorGUILayout.BeginHorizontal();
            for(int i=j;i<Mathf.Min(j+2,a.beats.Length);i++)
                if(GUILayout.Button(a.captions[i]+"   "+a.beats[i]))Frame(s,a.beats[i]);
            EditorGUILayout.EndHorizontal();
        }
        EditorGUI.BeginChangeCheck();
        s.view=(View)GUILayout.SelectionGrid((int)s.view,new[]{"固定全景","正面","侧面","背面","前侧","俯视","主视觉","手部","受方","高位","整场正","整场侧","整场背","整场前侧","整场俯"},3);
        s.pass=(Version)GUILayout.Toolbar((int)s.pass,new[]{"裸动作","核心效果","彩色审看","白模参考"});
        EditorGUILayout.Space();
        serializedObject.Update();
        foreach(string key in new[]{"join","showActor","showTarget","showWeapon","showOrigin","showCore","showPath","showLight","showResponse","guides","loop","speed","score","cameras"})
            EditorGUILayout.PropertyField(serializedObject.FindProperty(key),true);
        serializedObject.ApplyModifiedProperties();
        if(EditorGUI.EndChangeCheck()){s.Evaluate(s.frame);EditorUtility.SetDirty(s);EditorApplication.QueuePlayerLoopUpdate();}
        EditorGUILayout.LabelField("接入  "+s.join.First(a)+" → "+s.join.Last(a)+"    输出 "+s.join.Length(a)+" 帧");
        if(GUILayout.Button("重采样 / 重建几何")){s.Build();Frame(s,s.frame);}
        if(GUILayout.Button("导出彩色与白模 • 同步检查")){running=false;Batch.ExportNow(s);}
        if(GUILayout.Button("打开原生动作曲线")){Selection.activeObject=a.motion;EditorGUIUtility.PingObject(a.motion);}
        if(GUILayout.Button("编辑轨迹和阶段参数"))Selection.activeObject=a;
        if(GUILayout.Button("用参数恢复十台相机")){Undo.RecordObjects(s.cameras,"Restore framing");s.PlaceCameras();Frame(s,s.frame);}
    }
}
public static class Viewer {
    [MenuItem("C1/Select performance")]
    public static void Select(){var s=UnityEngine.Object.FindFirstObjectByType<Studio>();if(s){Selection.activeGameObject=s.gameObject;s.Evaluate(s.frame);}}
    [MenuItem("C1/Choose a skill")]
    public static void List(){Get();}
    public static void Get(){EditorWindow.GetWindow<Library>("李逍遥 · 动作").Show();}
}
public class Library:EditorWindow {
    Vector2 scroll;
    void OnGUI(){
        GUILayout.Label("C1  /  李逍遥     X48B-01",EditorStyles.boldLabel);
        scroll=GUILayout.BeginScrollView(scroll);
        var ids=AssetDatabase.FindAssets("t:Score",new[]{Author.Shelf});Array.Sort(ids,(p,q)=>string.CompareOrdinal(AssetDatabase.GUIDToAssetPath(p),AssetDatabase.GUIDToAssetPath(q)));
        foreach(string guid in ids){
            string path=AssetDatabase.GUIDToAssetPath(guid);
            var s=AssetDatabase.LoadAssetAtPath<Score>(path);if(!s)continue;
            if(!path.EndsWith("/k"+s.key+".asset"))continue;
            if(GUILayout.Button("k"+s.key+"    "+s.displayName+"     /    "+(s.end+1)+" f")){
                if(EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()){
                    EditorSceneManager.OpenScene(Author.Location(s.key));Viewer.Select();
                }
            }
        }
        GUILayout.EndScrollView();
    }
}
}