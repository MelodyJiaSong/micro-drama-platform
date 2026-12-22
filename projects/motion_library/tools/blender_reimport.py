import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("fbx")
    parser.add_argument("output_dir")
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--render-step", type=int, default=3)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return parser.parse_args(args)


def look_at(camera, target):
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()


def main():
    args = arguments()
    fbx = Path(args.fbx).resolve()
    output = Path(args.output_dir).resolve()
    frames_dir = output / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old_frame in frames_dir.glob("*.png"):
        old_frame.unlink()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    if fbx.suffix.lower() == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(fbx))
    else:
        bpy.ops.import_scene.fbx(filepath=str(fbx), automatic_bone_orientation=False, use_prepost_rot=True, ignore_leaf_bones=True)
    armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    if not armatures:
        raise RuntimeError("FBX reimport produced no armature")
    scene = bpy.context.scene
    action_ranges = [
        obj.animation_data.action.frame_range
        for obj in armatures
        if obj.animation_data and obj.animation_data.action
    ]
    if len(action_ranges) > 1:
        scene.frame_start = math.floor(max(item[0] for item in action_ranges))
        scene.frame_end = math.ceil(min(item[1] for item in action_ranges))
    elif action_ranges:
        scene.frame_start = math.floor(action_ranges[0][0])
        scene.frame_end = math.ceil(action_ranges[0][1])
    first = int(scene.frame_start)
    last = int(scene.frame_end)
    if last < first:
        raise RuntimeError("invalid imported frame range")
    sample_frames = sorted({round(first + (last - first) * index / max(args.samples - 1, 1)) for index in range(args.samples)})
    samples = []
    bounds = []
    for frame in sample_frames:
        scene.frame_set(frame)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        positions = {}
        for armature in armatures:
            evaluated = armature.evaluated_get(depsgraph)
            for bone in evaluated.pose.bones:
                point = evaluated.matrix_world @ bone.head
                if not all(math.isfinite(value) for value in point):
                    raise RuntimeError(f"non-finite bone position at frame {frame}: {bone.name}")
                positions[f"{armature.name}:{bone.name}"] = list(point)
        for obj in scene.objects:
            if obj.type != "MESH":
                continue
            evaluated = obj.evaluated_get(depsgraph)
            bounds.extend(evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box)
        samples.append({"frame": frame, "bone_positions": positions})
    if not bounds:
        raise RuntimeError("FBX reimport produced no mesh bounds")
    minimum = Vector(tuple(min(point[axis] for point in bounds) for axis in range(3)))
    maximum = Vector(tuple(max(point[axis] for point in bounds) for axis in range(3)))
    center = (minimum + maximum) / 2
    size = max(maximum - minimum)
    size = max(size, 1.0)
    camera_data = bpy.data.cameras.new("ReimportCamera")
    camera = bpy.data.objects.new("ReimportCamera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = center + Vector((size * 1.5, -size * 2.5, size * 1.1))
    look_at(camera, center)
    camera_data.clip_end = size * 20
    scene.camera = camera
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    render_frames = list(range(first, last + 1, args.render_step))
    if render_frames[-1] != last:
        render_frames.append(last)
    for index, frame in enumerate(render_frames):
        scene.frame_set(frame)
        scene.render.filepath = str(frames_dir / f"{index:04d}.png")
        bpy.ops.render.render(write_still=True)
    report = {
        "schema_version": 1,
        "type": "blender_reimport",
        "blender_version": bpy.app.version_string,
        "source_file": str(fbx),
        "source_format": fbx.suffix.lower().removeprefix("."),
        "source_sha256": hashlib.sha256(fbx.read_bytes()).hexdigest(),
        "frame_start": first,
        "frame_end": last,
        "fps": scene.render.fps / scene.render.fps_base,
        "armatures": [obj.name for obj in armatures],
        "mesh_objects": [obj.name for obj in scene.objects if obj.type == "MESH"],
        "sample_frames": sample_frames,
        "samples": samples,
        "finite_bone_positions": True,
        "render_frames": [str(frames_dir / f"{index:04d}.png") for index in range(len(render_frames))],
        "render_source_frames": render_frames,
        "render_fps": scene.render.fps / scene.render.fps_base / args.render_step,
    }
    report_path = output / "reimport.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "report": str(report_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
