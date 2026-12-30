using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace C6 {
[CustomEditor(typeof(C6Player))]
public sealed class C6Desk:Editor {
    static readonly string[] labels=System.Array.ConvertAll(Score.Cues,c=>c.key+"    "+c.title+"    /    "+c.slug);
    [MenuItem("C6/Open stage")]
    public static void Open() {
        if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        EditorSceneManager.OpenScene(C6Player.Scene);
        var player=Object.FindAnyObjectByType<C6Player>();
        Selection.activeGameObject=player.gameObject;
        player.Refresh();
        EditorApplication.ExecuteMenuItem("Window/General/Game");
    }
    [MenuItem("C6/Export selected")]
    public static void ExportSelected(){
        var player=Object.FindAnyObjectByType<C6Player>();
        if(!player)throw new System.InvalidOperationException("Open C6.unity");
        string d=EditorUtility.OpenFolderPanel("Empty output folder","","");
        if(string.IsNullOrEmpty(d))return;
        if(System.IO.Directory.GetFileSystemEntries(d).Length!=0){
            EditorUtility.DisplayDialog("C6","Choose an empty output folder.","OK");return;
        }
        Export.RenderSelected(player,d);
    }
    public override void OnInspectorGUI() {
        var p=(C6Player)target;
        var cue=p.Cue;
        EditorGUILayout.Space(10);
        EditorGUILayout.LabelField("C6     /     J43     /     30 fps",EditorStyles.boldLabel);
        EditorGUI.BeginChangeCheck();
        var choice=(ActionId)EditorGUILayout.Popup((int)p.action,labels);
        var a=(Angle)EditorGUILayout.EnumPopup("Camera",p.angle);
        var f=EditorGUILayout.IntSlider("Frame",p.frame,0,cue.frames-1);
        if(EditorGUI.EndChangeCheck()){
            Undo.RecordObject(p,"Select pose");p.Pause();p.angle=a;
            if(choice!=p.action)p.Choose(choice,Score.Cues[(int)choice].peak);else p.Go(f);
            EditorUtility.SetDirty(p);
        }
        EditorGUILayout.LabelField($"{p.frame/(float)Score.FPS:0.000} s    /    {p.Cue.frames/(float)Score.FPS:0.000} s");
        EditorGUILayout.BeginHorizontal();
        if(GUILayout.Button("|<")){p.Pause();p.Go(0);}
        if(GUILayout.Button("-1")){p.Pause();p.Go(p.frame-1);}
        if(GUILayout.Button(p.playing?"Pause":"Play")){if(p.playing)p.Pause();else p.Play();}
        if(GUILayout.Button("+1")){p.Pause();p.Go(p.frame+1);}
        if(GUILayout.Button("Peak")){p.Pause();p.Go(p.Cue.peak);}
        EditorGUILayout.EndHorizontal();
        EditorGUILayout.Space(4);
        int j=0;
        foreach(var beat in p.Cue.beats){
            if(j%5==0)EditorGUILayout.BeginHorizontal();
            if(GUILayout.Button(beat.ToString(),EditorStyles.miniButton)){p.Pause();p.Go(beat);}
            if(++j%5==0||j==p.Cue.beats.Length)EditorGUILayout.EndHorizontal();
        }
        EditorGUILayout.Space(6);
        serializedObject.Update();
        EditorGUILayout.PropertyField(serializedObject.FindProperty("loop"));
        EditorGUILayout.PropertyField(serializedObject.FindProperty("playOnStart"));
        EditorGUILayout.PropertyField(serializedObject.FindProperty("playbackSpeed"));
        EditorGUILayout.PropertyField(serializedObject.FindProperty("layers"),true);
        if(serializedObject.ApplyModifiedProperties())p.Refresh();
        if(GUILayout.Button("Rebuild pose"))p.Refresh();
        if(GUILayout.Button("Export selected  /  output folder"))ExportSelected();
        if(p.playing)Repaint();
    }
}
}
