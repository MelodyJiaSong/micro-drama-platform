using System;
using System.IO;
using UnityEngine;

// 只用于摄影与动作校验的中性替身，无角色造型、无网络和声音。
[Serializable] public class SurveyLens {
    public string name;
    public float[] eye, target;
    public float lensMm, sensorMm;
}
[Serializable] public class SurveyTake {
    public string name, instance, project, geometry, motion;
    public SurveyLens camera;
    public float[] travel;
    public float duration;
    public int fps, count, total, frameStart;
}
[Serializable] public class StagePart {
    public string title;
    public float[] color;
}
[Serializable] public class StageData {
    public string name, source, meshSource, bytesSha;
    public StagePart[] geometry, actors;
}
[ExecuteAlways]
public sealed class MeasuredTake : MonoBehaviour {
    public Camera lens;
    public Transform[] solids;
    public TextAsset motion;
    public SurveyTake take;
    public bool followClock;
    public int current;
    float[] values;
    public static Vector3 Native(float[] p) {return new Vector3(p[0],p[2],p[1]);}
    public void Sample(int frame){
        if(take==null || lens==null || motion==null || take.count<1)return;
        if(values==null || values.Length!=motion.bytes.Length/4){
            var raw=motion.bytes;
            values=new float[raw.Length/4];
            Buffer.BlockCopy(raw,0,values,0,raw.Length);
            if(values.Length!=take.count*take.total*10)throw new InvalidDataException("动作字节与人台数量不符");
        }
        current=Mathf.Clamp(frame,0,take.count-1);
        var pose=take.camera;
        var move=Native(take.travel)*(current/(float)(take.count-1)-.5f);
        lens.transform.position=Native(pose.eye)+move;
        lens.transform.rotation=Quaternion.LookRotation(Native(pose.target)-Native(pose.eye),Vector3.up);
        lens.aspect=16f/9f;
        lens.fieldOfView=Mathf.Rad2Deg*2*Mathf.Atan(pose.sensorMm/(2*pose.lensMm*lens.aspect));
        int a=current*take.total*10;
        for(int i=0;i<solids.Length;i++,a+=10){
            var ob=solids[i];var u=values;
            ob.SetPositionAndRotation(new Vector3(u[a],u[a+1],u[a+2]),new Quaternion(u[a+3],u[a+4],u[a+5],u[a+6]));
            ob.localScale=new Vector3(u[a+7],u[a+8],u[a+9]);
            ob.gameObject.SetActive(Mathf.Max(u[a+7],u[a+8],u[a+9])>.00001f);
        }
    }
    void Update(){
        if(Application.isPlaying && followClock)Sample(Mathf.FloorToInt(Time.time*take.fps)%Mathf.Max(take.count,1));
    }
    [ContextMenu("检查当前帧")] public void Show(){ Sample(current); }
}

