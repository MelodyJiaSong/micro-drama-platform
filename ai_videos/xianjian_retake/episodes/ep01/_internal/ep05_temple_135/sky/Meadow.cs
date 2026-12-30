using UnityEngine;
using C6;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
using static C6.Performance;
namespace TempleProduction {
  public sealed partial class TempleRig {
    public bool Foot=>shot=="ep05_s6_st4a";
    public bool Solo=>Foot||shot=="ep05_s6_st5";
    public void Rise(int index) {
        time=index/24f;Peak.Seconds=time;Peak.Shot=Foot?1:2;
        rigFrame=Foot?-140f+time*30:timing[index];
        Shader.SetGlobalFloat("_LessonSec",time);
        Shader.SetGlobalFloat("_Takeoff",Foot?1:0);
        Shader.SetGlobalFloat("_FirstLight",clay?0:Foot?1-E(time,1.98f,3.49f):E(time,27.51f,29.945f));
        stage.SetPose(ActionId.Lesson,rigFrame,Angle.Master,stage.opt);
        if(!Solo)Student(time,stage.t);
        if(Foot)AtSole(time);else OverValley(time);
        if(clay)Lens.backgroundColor=new Color(.207f,.265f,.313f);
        var g=stage.blades;
        target=g.Count==0?V.zero:g[g.Count-1].tip;
        Shader.SetGlobalVector("_SteelSource",new Vector4(target.x,target.y,target.z,g.Count==0?0:.76f));
    }
    void Position(V eye,V target,float lens) {
        Aim=target;
        Lens.transform.SetPositionAndRotation(eye,Q.LookRotation(Aim-eye,Y));
        Lens.fieldOfView=2*Mathf.Atan(36f*9f/16f/(2*lens))*Mathf.Rad2Deg;
    }
    void AtSole(float t){
        V eye=Path(t,(0,P(1.137f,.135f,-.901f)),(1.74f,P(.968f,.187f,-.801f)),(2.59f,P(.608f,.178f,-.67f)),
          (3.24f,P(.486f,.143f,-.598f)),(3.6f,P(.308f,.17f,-.633f)),(4,P(.028f,.56f,-.811f)));
        V target=Path(t,(0,P(1.687f,.19f,-.061f)),(1.59f,P(1.691f,.169f,.003f)),(2.63f,P(1.586f,.176f,.011f)),
          (3.27f,P(1.57f,.182f,.012f)),(3.46f,P(1.61f,.298f,.005f)),(3.72f,P(1.61f,1.75f,.05f)),(4,P(1.63f,3.54f,.23f)));
        Position(eye,target,43);
    }
    void OverValley(float v) {
        // The whole demonstration is a single 28 mm move. Start in the air and drop below the subject.
        // Finish near the teacher as he lets out his breath. Keep the full flight, the moon and the earth in the same space.
        // Start a little above his right shoulder. The first bank shows the roof and ground far below.
        // The crane overtakes him in free fall, levels out and lets him descend into the far side of the frame.
        V eye=Path(v,(0,P(3.577f,35.426f,-7.476f)),(.875f,P(2.321f,31.797f,-8.904f)),
          (1.948f,P(.444f,23.333f,-10.525f)),(3.105f,P(-.856f,13.13f,-11.805f)),
          (4.315f,P(-1.041f,5.742f,-12.017f)),(5.159f,P(-.692f,2.581f,-11.78f)),(5.842f,P(-.351f,1.334f,-11.499f)),
          (6.144f,P(-.231f,1.235f,-11.42f)),(7.455f,P(.38f,1.418f,-8.94f)),
          (9.07f,P(.879f,1.254f,-7.114f)),(10.64f,P(.633f,1.411f,-8.248f)),(12.64f,P(.132f,1.291f,-8.426f)),
          (14.39f,P(-.233f,1.27f,-8.302f)),(15.72f,P(-.165f,1.581f,-9.41f)),(17.27f,P(-.076f,1.751f,-10.797f)),
          (19.31f,P(-.097f,2.285f,-11.295f)),(20.313f,P(.148f,3.554f,-11.44f)),(21.664f,P(.512f,4.84f,-11.581f)),
          (23.178f,P(.698f,4.331f,-11.295f)),(24.354f,P(.392f,2.975f,-10.936f)),(25.543f,P(-.038f,1.888f,-10.789f)),
          (26.822f,P(-.304f,1.71f,-10.624f)),(28.025f,P(-.667f,1.515f,-8.728f)),(29.993f,P(-1.377f,1.075f,-4.641f)));
        V aim=Path(v,(0,P(1.172f,27.423f,-3.42f)),(.875f,P(.749f,26.685f,-2.978f)),
          (1.948f,P(.28f,23.977f,-2.26f)),(3.105f,P(.103f,18.163f,-1.369f)),
          (4.315f,P(-.159f,9.422f,-.42f)),(5.159f,P(-.367f,4.331f,0)),(5.842f,P(-.251f,1.804f,0)),
          (6.155f,P(-.216f,1.352f,0)),(7.587f,P(-.216f,1.251f,0)),(9.481f,P(-.216f,1.284f,0)),(10.597f,P(-.216f,1.673f,0)),
          (12.247f,P(-.216f,1.522f,0)),(14.538f,P(-.216f,1.275f,0)),(15.674f,P(-.216f,1.31f,0)),(17.166f,P(-.216f,1.957f,0)),
          (19.511f,P(-.216f,2.072f,0)),(21.683f,P(-.247f,1.185f,-.178f)),(23.71f,P(-.234f,1.555f,-.113f)),
          (25.48f,P(-.191f,1.699f,.051f)),(26.942f,P(-.193f,1.895f,.082f)),(27.8f,P(-.336f,1.394f,-.115f)),
          (29.993f,P(-.193f,1.068f,-.152f)));
        Position(eye,aim,28);
    }
  }
}
