import argparse
import json
import math
from pathlib import Path
import sys

import bpy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("fbx", nargs="+")
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    options = parser.parse_args(args)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for filename in options.fbx:
        bpy.ops.import_scene.fbx(filepath=str(Path(filename).resolve()), automatic_bone_orientation=False, use_prepost_rot=True, ignore_leaf_bones=True)
    armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if len(armatures) < 2 or not meshes:
        raise RuntimeError("pair bundle requires at least two armatures and mesh geometry")
    bpy.context.scene.render.fps = 30
    bpy.context.scene.render.fps_base = 1
    ranges = [obj.animation_data.action.frame_range for obj in armatures if obj.animation_data and obj.animation_data.action]
    bpy.context.scene.frame_start = math.floor(min(item[0] for item in ranges))
    bpy.context.scene.frame_end = math.ceil(max(item[1] for item in ranges))
    output = Path(options.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    print(json.dumps({"ok": True, "output": str(output), "armatures": [obj.name for obj in armatures], "meshes": [obj.name for obj in meshes]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
