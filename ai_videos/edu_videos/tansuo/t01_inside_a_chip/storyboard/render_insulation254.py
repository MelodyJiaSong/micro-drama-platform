import json
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[5]
TOPIC = ROOT / "ai_videos/edu_videos/tansuo/t01_inside_a_chip"
OUT = TOPIC / "storyboard/frames/v7_14_insulation254_blender.png"
SIDE = TOPIC / "renders/revision254/blender/v7_14_insulation254_side.png"
BLEND = TOPIC / "renders/revision254/blender/v7_14_insulation254.blend"
REPORT = TOPIC / "renders/revision254/blender/render_report.json"
for path in (OUT, SIDE, BLEND, REPORT):
    path.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.world.color = (0.025, 0.035, 0.055)


def material(name, color, metallic=0.0, roughness=0.4, emission=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission[0], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission[1]
    return mat


silver = material("Upper conductor · silver", (0.58, 0.68, 0.78), 0.82, 0.24)
copper = material("Lower conductor · darker alloy", (0.32, 0.39, 0.48), 0.85, 0.28)
base_mat = material("Dark support", (0.045, 0.065, 0.09), 0.55, 0.32)
blue = material("Cool signal edge", (0.08, 0.35, 0.65), 0.35, 0.25, ((0.12, 0.55, 1.0), 2.0))

glass = bpy.data.materials.new("Transparent dielectric")
glass.use_nodes = True
nodes = glass.node_tree.nodes
links = glass.node_tree.links
nodes.clear()
output = nodes.new("ShaderNodeOutputMaterial")
transparent = nodes.new("ShaderNodeBsdfTransparent")
surface = nodes.new("ShaderNodeBsdfPrincipled")
surface.inputs["Base Color"].default_value = (0.32, 0.62, 0.78, 1.0)
surface.inputs["Roughness"].default_value = 0.15
surface.inputs["Metallic"].default_value = 0.05
mix = nodes.new("ShaderNodeMixShader")
mix.inputs[0].default_value = 0.08
links.new(transparent.outputs[0], mix.inputs[1])
links.new(surface.outputs[0], mix.inputs[2])
links.new(mix.outputs[0], output.inputs[0])


def cube(name, location, scale, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        modifier = obj.modifiers.new("Rounded machined edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 4
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def beam(name, start, end, width, height, mat):
    start_v, end_v = Vector(start), Vector(end)
    delta = end_v - start_v
    obj = cube(name, (start_v + end_v) / 2, (delta.length, width, height), mat, 0.08)
    obj.rotation_euler = delta.to_track_quat("X", "Z").to_euler()
    return obj


def area(name, location, energy, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector((0, 0, 1.5)) - obj.location).to_track_quat("-Z", "Y").to_euler()


cube("Support base", (0, 0, -0.15), (11.5, 11.5, 0.3), base_mat, 0.15)
cube("Lower dielectric bed", (0, 0, 0.35), (10.2, 10.2, 0.25), glass, 0.03)
cube("Thick transparent insulation between crossing conductors", (0, 0, 1.85), (9.6, 9.6, 1.45), glass, 0.03)

lower_z = 0.85
upper_z = 3.0
beam("Lower wire · southwest to northeast", (-4.7, -4.7, lower_z), (4.7, 4.7, lower_z), 0.52, 0.25, copper)
beam("Upper wire · northwest to southeast", (-4.7, 4.7, upper_z), (4.7, -4.7, upper_z), 0.52, 0.25, silver)
beam("Upper signal edge", (-4.7, 4.7, upper_z + 0.135), (4.7, -4.7, upper_z + 0.135), 0.055, 0.025, blue)
beam("Lower signal edge", (-4.7, -4.7, lower_z + 0.135), (4.7, 4.7, lower_z + 0.135), 0.055, 0.025, blue)

bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.32, depth=upper_z - lower_z, location=(4.7, 0, (upper_z + lower_z) / 2))
via = bpy.context.object
via.name = "Separate designed vertical via · away from crossing"
via.data.materials.append(silver)
beam("Via lower branch", (3.4, 0, lower_z), (4.7, 0, lower_z), 0.42, 0.22, copper)
beam("Via upper branch", (3.4, 0, upper_z), (4.7, 0, upper_z), 0.42, 0.22, silver)

area("Large soft key", (1, -5, 11), 1800, (0.72, 0.85, 1.0), 7.0)
area("Warm rim", (-6, 3, 7), 1300, (1.0, 0.78, 0.52), 5.0)
area("Dielectric edge light", (5, 6, 6), 1500, (0.35, 0.65, 1.0), 4.0)

camera_data = bpy.data.cameras.new("Crossing camera")
camera = bpy.data.objects.new("Crossing camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera_data.type = "ORTHO"
camera_data.ortho_scale = 15.2
main_location = Vector((10, -13, 11))
main_target = Vector((0, 0, 1.45))
camera.location = main_location
camera.rotation_euler = (main_target - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = str(OUT)
bpy.ops.render.render(write_still=True)

camera.location = (12, 0, 5)
camera.rotation_euler = (Vector((0, 0, 1.5)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = str(SIDE)
bpy.ops.render.render(write_still=True)

camera.location = main_location
camera.rotation_euler = (main_target - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = str(OUT)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
REPORT.write_text(json.dumps({
    "main_image": str(OUT.relative_to(ROOT)).replace("\\", "/"),
    "side_evidence": str(SIDE.relative_to(ROOT)).replace("\\", "/"),
    "blend": str(BLEND.relative_to(ROOT)).replace("\\", "/"),
    "lower_conductor_center_height": lower_z,
    "upper_conductor_center_height": upper_z,
    "vertical_center_separation": upper_z - lower_z,
    "central_metal_contact": False,
    "designed_via_location": [4.7, 0],
    "route": "local_blender_no_paid_generation"
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"image": str(OUT), "side": str(SIDE), "blend": str(BLEND)}, ensure_ascii=False))
