using UnityEngine;
namespace C1 {
// Unitless acting channels; animated by one native .anim per score. Sampled before the IK pass.
public sealed class Cues : MonoBehaviour {
    public float travel, rightStep, leftStep, rightLift, leftLift;
    public float gather, send, transfer, turn, bow, follow, focus, breath;
    public float wind, bloom, reaction, resolve, close, wrist, accent;
}
}