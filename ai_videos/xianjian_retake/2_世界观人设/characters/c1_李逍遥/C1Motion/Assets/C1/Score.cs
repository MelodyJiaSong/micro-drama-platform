using System;
using UnityEngine;
namespace C1 {
public enum Version { Body, Core, Composite, White }
public enum View { Wide, Face, Side, Back, ThreeQuarter, Top, Hero, Hand, Contact, High, FieldFront, FieldSide, FieldBack, FieldThree, FieldTop }
[CreateAssetMenu(fileName="C1_Score",menuName="C1/Performance")]
public sealed class Score : ScriptableObject {
    [Header("Source • original game time")]
    public int key=1001;
    public string displayName="御剑术";
    public string sourceTake="yu_base";
    public int sourceSkill=345;
    public int originMs=4030;
    public int fps=50,end=158,ready=38,release=60,impact=95,peak=101,settle=123,home=143;
    public int[] beats;
    public string[] captions;
    public AnimationClip motion;
    [Header("Screen axis and height • metres")]
    public Vector3 origin=new Vector3(1.68f,0,-.36f);
    public Vector3 mark=new Vector3(-1.51f,0,.14f);
    [HideInInspector]public Vector3 referenceMark=new Vector3(-1.51f,0,.14f);
    public Vector3 MoveField=>mark-referenceMark;
    public Vector3 Station(int i){
        if(i==0)return mark;
        if(support!=null&&support.Length>=i)return support[i-1]+MoveField;
        return mark+(i==1?new Vector3(-.85f,0,1.225f):new Vector3(.28f,0,1.995f));
    }
    public Vector3 emergence=new Vector3(1.10f,2.31f,.11f);
    public Vector3 crossing=new Vector3(0,1.13f,0);
    [Range(.70f,1.55f)] public float bladeScale=1;
    [Range(0,2)] public float flare=1;
    [Range(0,2)] public float clothMotion=1;
    [Range(0,1.4f)] public float reactionGain=1;
    public bool Falling=>key==1006||key==1012;
    public bool Benefit=>Falling||key==1008||key==1013||key==1015;
    public bool Care=>key==1004||key==1009||key==1010||Benefit;
    public Vector3 CastFace=>Care&&targetCount>0?new Vector3(-.964f,0,.267f):Vector3.ProjectOnPlane(mark-origin,Vector3.up).normalized;
    public int targetCount=1;
    public string variant;
    [Header("Field positions and emission schedules")]
    public Vector3[] support;
    public Vector3[] grid;
    [Header("Exit and companion • character-local egress")]
    public Vector3 egress=new Vector3(-1.56f,0,-2.76f);
    public Vector3 companionOrigin=new Vector3(1.679f,0,.754f);
    public Vector3 companionEgress=new Vector3(-1.56f,0,-2.76f);
    [Range(.6f,1.2f)] public float companionSpeed=.73f;
    [Range(.62f,1.50f)] public float fieldScale=1;
    [Range(0,1.35f)] public float depthScale=1;
    [Range(.6f,1.3f)] public float spiritScale=1;
    public float stepLength=.31f;
    public Vector3 frameCentre=new Vector3(0,1.20f,0);
    [Range(2,12)] public float verticalSpan=3.35f;
    public float wideFocalLength=51;
    public Vector3 heroCamera=new Vector3(-3.5f,1.52f,-4.65f);
    public Vector3 heroAim=new Vector3(.06f,1.2f,0);
    [Range(16,85)] public float heroFov=33;
}
}
