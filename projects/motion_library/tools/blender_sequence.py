import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("output_dir")
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return parser.parse_args(args)


def look_at(camera, target):
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()


def schedule(manifest):
    transition = manifest.get("transition_frames", 0)
    cursor = 1
    result = []
    for index, item in enumerate(manifest["actions"]):
        duration = item["end_frame"] - item["start_frame"]
        if duration <= transition and index:
            raise RuntimeError(f"action too short for transition: {item['motion_id']}")
        result.append({**item, "timeline_start": cursor, "timeline_end": cursor + duration - 1})
        cursor += duration - (transition if index < len(manifest["actions"]) - 1 else 0)
    if cursor - 1 != manifest["frames"]:
        raise RuntimeError(f"sequence must contain exactly {manifest['frames']} frames, got {cursor - 1}")
    return result, transition


def sample_action(item):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=item["fbx"], automatic_bone_orientation=False, use_prepost_rot=True, ignore_leaf_bones=True)
    imported = set(bpy.data.objects) - before
    source = next(obj for obj in imported if obj.type == "ARMATURE")
    if source.animation_data is None or source.animation_data.action is None:
        raise RuntimeError(f"no armature action: {item['motion_id']}")
    bone_names = [bone.name for bone in source.pose.bones]
    samples = []
    for frame in range(item["start_frame"], item["end_frame"]):
        bpy.context.scene.frame_set(item.get("hold_frame", frame))
        evaluated = source.evaluated_get(bpy.context.evaluated_depsgraph_get())
        samples.append({name: evaluated.pose.bones[name].matrix_basis.copy() for name in bone_names})
    action_sha = hashlib.sha256(Path(item["fbx"]).read_bytes()).hexdigest()
    for obj in imported:
        bpy.data.objects.remove(obj, do_unlink=True)
    return samples, bone_names, action_sha


def blended_matrix(previous, current, factor):
    previous_location, previous_rotation, previous_scale = previous.decompose()
    current_location, current_rotation, current_scale = current.decompose()
    location = previous_location.lerp(current_location, factor)
    rotation = previous_rotation.slerp(current_rotation, factor)
    scale = previous_scale.lerp(current_scale, factor)
    return Matrix.LocRotScale(location, rotation, scale)


def main():
    args = arguments()
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    output = Path(args.output_dir).resolve()
    frames_dir = output / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old_frame in frames_dir.glob("*.png"):
        old_frame.unlink()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.fps = manifest["fps"]
    scene.render.fps_base = 1
    cuts, transition = schedule(manifest)
    bpy.ops.import_scene.fbx(filepath=cuts[0]["fbx"], automatic_bone_orientation=False, use_prepost_rot=True, ignore_leaf_bones=True)
    target = next(obj for obj in scene.objects if obj.type == "ARMATURE")
    target_name = target.name
    target.animation_data_create()
    target.animation_data.action = None
    baked = bpy.data.actions.new(output.name)
    target.animation_data.action = baked
    target.animation_data.action_slot = baked.slots.new("OBJECT", target.name)
    actions = []
    target_bones = [bone.name for bone in target.pose.bones]
    for item in cuts:
        samples, source_bones, action_sha = sample_action(item)
        missing = set(target_bones) - set(source_bones)
        if missing:
            raise RuntimeError(f"missing bones {sorted(missing)}: {item['motion_id']}")
        actions.append(samples)
        item["fbx_sha256"] = action_sha
    for index, item in enumerate(cuts):
        samples = actions[index]
        for offset, frame_samples in enumerate(samples):
            timeline_frame = item["timeline_start"] + offset
            factor = 0.0
            if index and offset < transition:
                factor = (offset + 1) / (transition + 1)
                factor = factor * factor * (3 - 2 * factor)
            for bone_name in target_bones:
                matrix = frame_samples[bone_name]
                if factor:
                    previous = actions[index - 1][len(actions[index - 1]) - transition + offset][bone_name]
                    matrix = blended_matrix(previous, matrix, factor)
                location, rotation, scale = matrix.decompose()
                bone = target.pose.bones[bone_name]
                bone.rotation_mode = "QUATERNION"
                bone.location = location
                bone.rotation_quaternion = rotation
                bone.scale = scale
                bone.keyframe_insert("location", frame=timeline_frame, group=bone_name)
                bone.keyframe_insert("rotation_quaternion", frame=timeline_frame, group=bone_name)
                bone.keyframe_insert("scale", frame=timeline_frame, group=bone_name)
    baked.use_fake_user = True
    scene.frame_start = 1
    scene.frame_end = manifest["frames"]
    blend_path = output / "sequence.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.context.scene
    target = bpy.data.objects[target_name]
    bpy.context.view_layer.update()
    bounds = []
    root_samples = []
    for frame in range(1, manifest["frames"] + 1):
        scene.frame_set(frame)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        evaluated = target.evaluated_get(depsgraph)
        root = evaluated.pose.bones.get("pelvis") or evaluated.pose.bones.get("root") or evaluated.pose.bones[0]
        position = evaluated.matrix_world @ root.head
        rotation = (evaluated.matrix_world @ root.matrix).to_quaternion()
        if not all(math.isfinite(value) for value in position):
            raise RuntimeError(f"non-finite sequence root at frame {frame}")
        root_samples.append({"frame": frame, "position": list(position), "rotation": list(rotation)})
        for obj in scene.objects:
            if obj.type == "MESH":
                evaluated_mesh = obj.evaluated_get(depsgraph)
                bounds.extend(evaluated_mesh.matrix_world @ Vector(corner) for corner in evaluated_mesh.bound_box)
    transitions = []
    for item in cuts[1:]:
        frame = item["timeline_start"]
        before = root_samples[frame - 2]
        after = root_samples[frame - 1]
        transitions.append({
            "motion_id": item["motion_id"],
            "frame": frame,
            "end_frame": frame + transition - 1,
            "transition_frames": transition,
            "root_distance_m": (Vector(after["position"]) - Vector(before["position"])).length,
            "root_rotation_degrees": math.degrees(2 * math.acos(min(1.0, abs(sum(a * b for a, b in zip(before["rotation"], after["rotation"])))))),
        })
    minimum = Vector(tuple(min(point[axis] for point in bounds) for axis in range(3)))
    maximum = Vector(tuple(max(point[axis] for point in bounds) for axis in range(3)))
    center = (minimum + maximum) / 2
    size = max(max(maximum - minimum), 1.0)
    bpy.ops.mesh.primitive_plane_add(size=size * 4, location=(center.x, center.y, minimum.z - 0.01))
    floor = bpy.context.object
    floor.name = "SequenceFloor"
    material = bpy.data.materials.new("SequenceFloorMaterial")
    material.diffuse_color = (0.035, 0.04, 0.05, 1.0)
    floor.data.materials.append(material)
    camera_data = bpy.data.cameras.new("SequenceCamera")
    camera = bpy.data.objects.new("SequenceCamera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = center + Vector((size * 1.35, -size * 2.6, size * 1.05))
    look_at(camera, center)
    camera_data.clip_end = size * 20
    scene.camera = camera
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    render_step = manifest.get("render_step", 1)
    render_frames = list(range(1, manifest["frames"] + 1, render_step))
    if render_frames[-1] != manifest["frames"]:
        render_frames.append(manifest["frames"])
    for index, frame in enumerate(render_frames):
        scene.frame_set(frame)
        scene.render.filepath = str(frames_dir / f"{index:04d}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    report = {
        "schema_version": 2,
        "type": "sequence_review",
        "method": "per-frame local-bone baking with smoothstep crossfades",
        "manifest": str(manifest_path),
        "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "blend": str(blend_path),
        "frames": manifest["frames"],
        "fps": manifest["fps"],
        "cuts": cuts,
        "transitions": transitions,
        "finite_root_positions": True,
        "render_frames": [str(frames_dir / f"{index:04d}.png") for index in range(len(render_frames))],
        "render_source_frames": render_frames,
        "render_fps": manifest["fps"] / render_step,
        "visual_review": "pending",
    }
    report_path = output / "sequence.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "report": str(report_path), "blend": str(blend_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
