import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_sequence import blended_matrix, sample_action, schedule


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("output_dir")
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return parser.parse_args(args)


def look_at(camera, target):
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()


def material(name, color):
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*color, 1.0)
    return result


def add_sword(scene):
    grip = bpy.data.objects.new("SwordGripTrack", None)
    scene.collection.objects.link(grip)
    blade_material = material("Sword blade", (0.72, 0.78, 0.84))
    dark_material = material("Sword hilt", (0.12, 0.14, 0.18))
    guard_material = material("Sword guard", (0.32, 0.35, 0.39))
    vertices = [
        (-0.025, 0, 0.07), (0, -0.006, 0.07), (0.025, 0, 0.07), (0, 0.006, 0.07),
        (-0.019, 0, 0.84), (0, -0.004, 0.84), (0.019, 0, 0.84), (0, 0.004, 0.84),
        (0, 0, 0.96),
    ]
    faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
             (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8), (3, 2, 1, 0)]
    mesh = bpy.data.meshes.new("JianBladeMesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(blade_material)
    blade = bpy.data.objects.new("JianBlade", mesh)
    scene.collection.objects.link(blade)
    blade.parent = grip
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.014, depth=0.18, location=(0, 0, -0.02))
    handle = bpy.context.object
    handle.name = "JianHandle"
    handle.data.materials.append(dark_material)
    handle.parent = grip
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.065))
    guard = bpy.context.object
    guard.name = "JianGuard"
    guard.scale = (0.17, 0.025, 0.018)
    guard.data.materials.append(guard_material)
    guard.parent = grip
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.021, location=(0, 0, -0.125))
    pommel = bpy.context.object
    pommel.name = "JianPommel"
    pommel.data.materials.append(guard_material)
    pommel.parent = grip
    return grip


def bake_character(manifest, cuts, transition, scene):
    bpy.ops.import_scene.fbx(filepath=cuts[0]["fbx"], automatic_bone_orientation=False, use_prepost_rot=True, ignore_leaf_bones=True)
    target = next(obj for obj in scene.objects if obj.type == "ARMATURE")
    target_name = target.name
    target.animation_data_create()
    target.animation_data.action = None
    baked = bpy.data.actions.new("SwordSequenceBody")
    target.animation_data.action = baked
    target.animation_data.action_slot = baked.slots.new("OBJECT", target.name)
    target_bones = [bone.name for bone in target.pose.bones]
    actions = []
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
    return target, target_name


def main():
    args = arguments()
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    output = Path(args.output_dir).resolve()
    frames_dir = output / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    resume = manifest.get("resume", False)
    if not resume:
        for old_frame in frames_dir.glob("*.png"):
            old_frame.unlink()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.fps = manifest["fps"]
    scene.render.fps_base = 1
    scene.frame_start = 1
    scene.frame_end = manifest["frames"]
    cuts, transition = schedule(manifest)
    target, target_name = bake_character(manifest, cuts, transition, scene)
    hand_name = manifest.get("grip_bone", "hand_r")
    if hand_name not in target.pose.bones:
        raise RuntimeError(f"missing sword grip bone: {hand_name}")
    sword = add_sword(scene)
    sword.rotation_mode = "QUATERNION"
    floor_material = material("Studio floor", (0.035, 0.04, 0.05))
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.005))
    floor = bpy.context.object
    floor.name = "StudioFloor"
    floor.data.materials.append(floor_material)
    camera_data = bpy.data.cameras.new("FollowCamera")
    camera = bpy.data.objects.new("FollowCamera", camera_data)
    scene.collection.objects.link(camera)
    camera_data.lens = 48
    camera_data.clip_end = 300
    scene.camera = camera
    prop_track = []
    camera_track = []
    previous_rotation = None
    smooth_focus = None
    smooth_distance = 4.4
    for frame in range(1, manifest["frames"] + 1):
        scene.frame_set(frame)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        evaluated = target.evaluated_get(depsgraph)
        for bone in evaluated.pose.bones:
            point = evaluated.matrix_world @ bone.head
            if not all(math.isfinite(value) for value in point):
                raise RuntimeError(f"non-finite bone position at frame {frame}: {bone.name}")
        hand = evaluated.matrix_world @ evaluated.pose.bones[hand_name].matrix
        rotation = hand.to_quaternion() @ Quaternion((0, 1, 0), -math.pi / 2)
        if previous_rotation is not None and previous_rotation.dot(rotation) < 0:
            rotation.negate()
        previous_rotation = rotation.copy()
        position = hand @ Vector((0, -0.035, 0))
        sword.location = position
        sword.rotation_quaternion = rotation
        sword.keyframe_insert("location", frame=frame)
        sword.keyframe_insert("rotation_quaternion", frame=frame)
        prop_track.append({"frame": frame, "position": list(position), "rotation_quaternion": list(rotation)})
        evaluated_mesh = next(obj for obj in scene.objects if obj.type == "MESH" and obj.name.startswith("SKM_"))
        bpy.context.view_layer.update()
        points = [evaluated_mesh.matrix_world @ Vector(corner) for corner in evaluated_mesh.evaluated_get(depsgraph).bound_box]
        blade = bpy.data.objects["JianBlade"].evaluated_get(depsgraph)
        points.extend(blade.matrix_world @ Vector(corner) for corner in blade.bound_box)
        minimum = Vector(tuple(min(point[axis] for point in points) for axis in range(3)))
        maximum = Vector(tuple(max(point[axis] for point in points) for axis in range(3)))
        center = (minimum + maximum) / 2
        focus = Vector((center.x, center.y, max(0.72, center.z)))
        height = max(maximum.z - minimum.z, 0.7)
        width = max(maximum.x - minimum.x, maximum.y - minimum.y)
        distance = max(3.8, height * 2.25, width * 2.0) * manifest.get("camera_margin", 1.0)
        smooth_focus = focus if smooth_focus is None else smooth_focus.lerp(focus, 0.28)
        smooth_distance = distance if frame == 1 else smooth_distance * 0.9 + distance * 0.1
        camera.location = smooth_focus + Vector((0.48, -0.84, 0.24)).normalized() * smooth_distance
        look_at(camera, smooth_focus)
        camera.keyframe_insert("location", frame=frame)
        camera.keyframe_insert("rotation_euler", frame=frame)
        camera_track.append({"frame": frame, "focus": list(smooth_focus), "distance": smooth_distance})
        if not all(math.isfinite(value) for value in position):
            raise RuntimeError(f"non-finite sword position at frame {frame}")
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "BOTH"
    scene.display.shading.background_type = "WORLD"
    scene.world.color = (0.055, 0.055, 0.055)
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene["prop_note"] = "Independent sword mesh driven by reconstructed right-hand transforms; not an independently detected object track."
    props_path = output / "sword_track.json"
    grips_path = output / "grips.json"
    blend_path = output / "sequence.blend"
    props_path.write_text(json.dumps({"schema_version": 1, "prop": "jian", "method": "right_hand_transform", "independent_object_tracking": False, "frames": prop_track}, ensure_ascii=False, indent=2), encoding="utf-8")
    grips_path.write_text(json.dumps({"schema_version": 1, "grip_bone": hand_name, "palm_offset": [0, -0.035, 0], "blade_axis": "negative_hand_local_y", "active_frames": [1, manifest["frames"]]}, ensure_ascii=False, indent=2), encoding="utf-8")
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    render_step = manifest.get("render_step", 1)
    render_frames = list(range(1, manifest["frames"] + 1, render_step))
    if render_frames[-1] != manifest["frames"]:
        render_frames.append(manifest["frames"])
    for index, frame in enumerate(render_frames):
        frame_path = frames_dir / f"{index:04d}.png"
        if resume and frame_path.is_file():
            continue
        scene.frame_set(frame)
        scene.render.filepath = str(frame_path)
        bpy.ops.render.render(write_still=True)
    report = {
        "schema_version": 1,
        "type": "sword_sequence" if len(cuts) > 1 else "blender_reimport",
        "blender_version": bpy.app.version_string,
        "manifest": str(manifest_path),
        "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "blend": str(blend_path),
        "frame_start": 1,
        "frame_end": manifest["frames"],
        "frames": manifest["frames"],
        "fps": manifest["fps"],
        "armatures": [target_name],
        "mesh_objects": [obj.name for obj in scene.objects if obj.type == "MESH"],
        "cuts": cuts,
        "transition_frames": transition,
        "props": str(props_path),
        "grips": str(grips_path),
        "camera_track": str(output / "camera_track.json"),
        "finite_sword_positions": True,
        "render_frames": [str(frames_dir / f"{index:04d}.png") for index in range(len(render_frames))],
        "render_source_frames": render_frames,
        "render_fps": manifest["fps"] / render_step,
        "visual_review": "pending",
    }
    (output / "camera_track.json").write_text(json.dumps(camera_track, ensure_ascii=False, indent=2), encoding="utf-8")
    if len(cuts) == 1:
        report["source_file"] = cuts[0]["fbx"]
        report["source_format"] = "fbx"
        report["source_sha256"] = cuts[0]["fbx_sha256"]
        report["finite_bone_positions"] = True
        report["sample_frames"] = sorted({1, manifest["frames"] // 2, manifest["frames"]})
    report_path = output / ("sequence.json" if len(cuts) > 1 else "reimport.json")
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "report": str(report_path), "blend": str(blend_path), "props": str(props_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
