using System;
using UnityEngine;

namespace C6 {
[ExecuteAlways,DisallowMultipleComponent]
public sealed class C6Player : MonoBehaviour {
    public const string Scene="Assets/Scenes/C6.unity";
    public ActionId action;
    public int frame=428;
    public Angle angle=Angle.Master;
    public Layers layers=new Layers();
    public bool loop=true,playOnStart=true;
    [Range(.05f,2)]public float playbackSpeed=1;
    [NonSerialized] public Stage stage;
    [NonSerialized] public bool playing;
    double clock;
    float extra;
    bool dirty;
    public Cue Cue=>Score.Cues[(int)action];
    public void Refresh(){
        if(!isActiveAndEnabled)return;
        if(stage==null||!stage.Root)stage=new Stage(transform);
        frame=Mathf.Clamp(frame,0,Cue.frames-1);
        stage.SetPose(action,frame,angle,layers);
        dirty=false;
    }
    public void Go(int f){
        frame=Mathf.Clamp(f,0,Cue.frames-1);
        Refresh();
    }
    public void Choose(ActionId id,int at=0){
        action=id;extra=0;Go(at);
    }
    public void Pause(){playing=false;}
    public void Play(){
        if(frame>=Cue.frames-1)Go(0);
        clock=Time.realtimeSinceStartupAsDouble;
        extra=0;playing=true;
    }
    public void Advance(float seconds) {
        extra+=Mathf.Max(0,seconds)*Score.FPS*playbackSpeed;
        int whole=Mathf.FloorToInt(extra+.00005f);
        if(whole<1)return;
        extra-=whole;
        int at=frame+whole;
        if(at>=Cue.frames){
            if(!loop){Pause();at=Cue.frames-1;}
            else at%=Cue.frames;
        }
        Go(at);
    }
    void OnValidate(){dirty=true;}
    void OnEnable(){
        dirty=true;
#if UNITY_EDITOR
        UnityEditor.EditorApplication.update-=EditorTick;
        UnityEditor.EditorApplication.update+=EditorTick;
#endif
    }
    void Start(){
        if(Application.isPlaying){
            if(playOnStart){Go(0);Play();}else Refresh();
        }else if(!Application.isBatchMode)Refresh();
    }
    void OnDisable(){
#if UNITY_EDITOR
        UnityEditor.EditorApplication.update-=EditorTick;
#endif
        Pause();stage?.Dispose();stage=null;
    }
    void Update(){
        if(!Application.isPlaying)return;
        Tick();
    }
    void Tick(){
        if(dirty)Refresh();
        if(!playing)return;
        double now=Time.realtimeSinceStartupAsDouble;
        Advance((float)(now-clock));
        clock=now;
    }
#if UNITY_EDITOR
    void EditorTick(){
        if(!this||Application.isPlaying||Application.isBatchMode||!isActiveAndEnabled||
            UnityEditor.EditorApplication.isCompiling||UnityEditor.EditorApplication.isUpdating)return;
        if(!dirty&&!playing)return;
        Tick();
        UnityEditor.EditorApplication.QueuePlayerLoopUpdate();
        UnityEditor.SceneView.RepaintAll();
    }
#endif
}
}
