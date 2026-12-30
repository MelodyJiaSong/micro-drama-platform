using UnityEngine;
namespace C1 {
public sealed partial class Performer {
    static float FloorHeight(MeshFilter piece){
        float height=float.MaxValue;
        foreach(var p in piece.sharedMesh.vertices)height=Mathf.Min(height,piece.transform.TransformPoint(p).y);
        return height;
    }
}
}
