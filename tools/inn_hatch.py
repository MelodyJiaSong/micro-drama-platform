"""Temporary camera and light setup for EP01's bedside hatch inserts in Blender.

Keep the standing architecture and the inspector's bright cellar views intact.
These are separate lighting setups for an empty insert, never climbing clearance.
"""
from __future__ import annotations

import math

# Relative to the bedroom's southwest corner in the master, in metres.
ORIGIN = (5., -.5, 3.6)
CAMERAS = {
    "story": ((5.592, 2.808, 2.288), (2.758, 5.628, -.262), 76.1),
    "cut": ((3.683, 3.086, 1.884), (2.825, 5.664, -.122), 74.48),
}
CELLAR_LAMPS = ("柴房", "窗外散光", "折廊余光", "石墙返光", "暖光入隙",
                "东柴反光", "杆侧回光", "门口旧纸回光")


def dress(scene):
    """Add removable black flags outside the opening and warm light through a cookie."""
    import bpy
    from mathutils import Vector

    rig = bpy.data.collections.new("EP01 · 暗口空镜专用 · 临时控光")
    scene.collection.children.link(rig)

    def place(obj, pos, target):
        rig.objects.link(obj)
        obj.location = Vector(ORIGIN) + Vector(pos)
        obj.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat("-Z", "Y").to_euler()

    def lamp(name, pos, target, power, radius, color, degrees):
        data = bpy.data.lights.new(name, "SPOT")
        data.energy, data.color = power, color
        data.shadow_soft_size = radius
        data.spot_size = math.radians(degrees)
        data.spot_blend = .83
        place(bpy.data.objects.new("镜外 · " + name, data), pos, target)

    material = bpy.data.materials.new("黑绒控光布")
    if not material.use_nodes:
        material.use_nodes = True
    node = material.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (.004, .0028, .0021, 1)
    node.inputs["Roughness"].default_value = .93
    node.inputs["Specular IOR Level"].default_value = .02

    def flag(name, pos, span):
        mesh = bpy.data.meshes.new("光旗")
        vertices = [(i*span[0]/2, j*span[1]/2, k*span[2]/2)
                    for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        mesh.from_pydata(vertices, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                                      (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        mesh.update()
        mesh.materials.append(material)
        ob = bpy.data.objects.new("收光 · " + name, mesh)
        rig.objects.link(ob)
        ob.location = Vector(ORIGIN) + Vector(pos)

    for ob in scene.objects:
        if ob.type != "LIGHT":
            continue
        if any(key in ob.name for key in CELLAR_LAMPS) or ob.matrix_world.translation.z < 3.55:
            ob.hide_render = True
        elif ob.name.startswith("卧 · "):
            ob.data = ob.data.copy()
            ob.data.energy *= .45

    # None crosses the opening. Its actual bounds are X 2.30–3.20, Y 5.20–6.20.
    flag("窗外侧", (2.717, 6.244, -1.027), (1.92, .012, 1.60))
    flag("床影侧", (2.253, 5.612, -1.027), (.012, 1.272, 1.60))
    flag("东侧", (3.268, 5.612, -1.027), (.012, 1.272, 1.60))
    lamp("杆侧亮边", (3.139, 5.168, -.293), (2.42, 5.961, -.43), 30, .051, (1, .65, .41), 34)
    lamp("杆端侧光", (3.178, 5.374, -.164), (2.415, 5.97, -.235), 26, .035, (1, .75, .54), 22)
    lamp("窗下侧光", (4.45, 6.216, 1.839), (3.442, 5.138, .002), 493, .014, (1, .78, .51), 19)
    for j in range(6):
        flag("窗外遮扉" + str(j), (3.929, 5.512 + j*.074, .917), (.58, .024, .003))
    for j in range(4):
        flag("花格投影" + str(j), (3.844 + j*.118, 5.675, .918), (.040, .55, .004))
    scene.cycles.diffuse_bounces = 2
    cameras = {}
    for name, (pos, target, lens) in CAMERAS.items():
        data = bpy.data.cameras.new(name)
        data.lens, data.sensor_width, data.sensor_fit, data.clip_start = lens, 36, "HORIZONTAL", .01
        cameras[name] = bpy.data.objects.new("接戏 · " + name, data)
        place(cameras[name], pos, target)
    bpy.context.view_layer.update()
    return cameras
