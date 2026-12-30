from pathlib import Path
w=Path(__file__).resolve().parent
s=(w/'guides.py').read_text('utf-8-sig').replace('[(2,13),(4,86)]','[(2,13)]').replace("f'letter{key}.png'","f'exact{key}.png'").replace('V((.65,.65,.52))','V((.8,.8,1.48))').replace(' for o in list(s.objects):'," cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_quaternion',frame=frame);s.frame_set(frame)\n for o in list(s.objects):")
exec(s)
