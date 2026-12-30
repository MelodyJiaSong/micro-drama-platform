"""Open a registered site on one of its cameras in a new Blender process.

    blender --python tools/open_environment.py -- xianjian_retake yuhang bed front
"""
from pathlib import Path
import hashlib
import json
import math
import re
import sys


# Named cameras are embedded in the signed master but only the five main
# angles belong to the photo layout. Never synthesize object names from input.
INN_DETAIL_ANGLES = {
    "bed": "film desk route hinge door west threshold latch under window aisle",
    "store": "pole foot dark walk steps ground textile",
    "hall": "from_store from_stair counter east return diagonal service corner port ledgerfoot ledgerout floor under kitchenturn outrooms",
    "loft": "landing toward_bed west cross passage across drama fromdoor floor three locwest locmiddle locbed",
    "kitchen": "walk fire shelves",
    "west": "scrolls entrance desk tablecut cabinet back_sill",
    "middle": "scrolls entrance desk",
    "sickbed": "threshold bedside headboard exit",
    "inn": "cut lane street bend depth westlane eastlane backlane doorin roof lintel wash",
}


def inn_review_angles(card, files):
    """Select only cameras actually seen in the independent review of this room."""
    labels = {Path(file["path"]).stem: key for key, file in files.items()}
    for key, description in (("reverse", "反向"), ("side", "侧向"), ("wide", "广角空间总览"), ("plan", "俯视布局")):
        if description in files:
            yield key, description
    for key in INN_DETAIL_ANGLES.get(card, "").split():
        stem = key if card in {"bed", "store"} else card+"_"+key
        if stem in labels:
            yield key, labels[stem]


def checked_file(root, owner, table, link):
    item = table[link["id"]]
    path = (root / item["path"]).resolve()
    if (item["status"] == "retired" or not path.is_relative_to(owner)
            or any(item[k] != link[k] for k in ("version", "sha256"))):
        raise ValueError("工程引用已失效")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != link["sha256"]:
            raise ValueError("文件摘要已变更，请先复核资产")
    return path


def resolve(root, drama, instance, card, angle):
    if any(not re.fullmatch(r"[a-zA-Z0-9_一-龥-][a-zA-Z0-9_一-龥.-]*", key) for key in (drama, instance, card, angle)):
        raise ValueError("剧目、实例、机位或视角有误")
    owner = (root / "ai_videos" / drama).resolve()
    if not owner.is_relative_to((root / "ai_videos").resolve()):
        raise ValueError("剧目路径无效")
    catalog = json.loads((owner / "_internal/asset_registry.json").read_bytes())
    site = catalog["buildings"][instance]
    table = {a["id"]: a for a in catalog["assets"]}
    path = checked_file(root, owner, table, site["blender"])
    plan = checked_file(root, owner, table, site["layout"])
    env = catalog["environments"][card]
    state = env if env["instance"] == instance else env["variants"][instance]
    if (catalog["drama"] != drama or state["blender"] != site["blender"]
            or state["layout"] != site["layout"] or card not in site["cameras"]
            or path.suffix.lower() != ".blend"):
        raise ValueError("机位与当前实例不一致")
    views = json.loads(plan.read_bytes())[card]["views"]
    if angle == "default":
        camera = site["cameras"][card]
    elif (drama, instance, card) == ("xianjian_retake", "yuhang", "bed") and angle in {"story", "cut"}:
        # These two set-ups start at the registered hinge. Lights and flags are transient.
        camera = site["cameras"][card] + "_hinge"
    elif angle in views:
        camera = views[angle]["camera"]
    elif (drama == "xianjian_retake" and site["site"] == "yuhang"
          and angle in INN_DETAIL_ANGLES.get(card, "").split()):
        camera = site["cameras"][card] + "_" + angle
    else:
        raise ValueError("本机位未登记所选视角")
    return path, site["scene"], camera


def inn_plan_frame(card):
    """Orthographic span in metres and H/W of the still. Include both thresholds."""
    return {
        "bed": (8.7, 7.8/8.7), "store": (6.68, 8.23/6.68),
        "hall": (20.5, .65), "loft": (24., .58), "inn": (42.61, .9),
        "sickbed": (10.113, .76), "kitchen": (9.31, .985),
        "west": (8.8, .84), "middle": (8.8, .84),
        "lower": (8.8, .9), "annex": (8.8, .9),
    }.get(card)


def inn_plan_clip(card, height):
    # The canopy, pendant and gallery otherwise hide the table, bed and doorway.
    plane = {"bed": 5.64, "store": 2.04,
             "sickbed": 1.55, "kitchen": 1.55, "lower": 1.55, "annex": 1.55,
             "west": 5.16, "middle": 5.16, "hall": 3.018}.get(card)
    return .026 if plane is None else max(.026, height - plane)


def set_inn_plan(camera, card, scene=None):
    """Use the same orthographic cut in a project, an inspection still or a launch."""
    frame = inn_plan_frame(card)
    if not frame or camera.data.type != "ORTHO":
        return
    camera.data.ortho_scale = frame[0]
    if scene is not None:
        scene.render.resolution_y = round(scene.render.resolution_x * frame[1])
    camera.data.clip_start = inn_plan_clip(card, camera.location.z)


def open_on_camera(root, drama, instance, card, angle="front", action="closed"):
    import bpy

    path, scene_name, name = resolve(root, drama, instance, card, angle)
    inn = (drama, instance) == ("xianjian_retake", "yuhang")
    if action not in ("open", "closed", "ajar") or (
        action == "open" and not (inn and card in ("bed", "store"))
    ) or (action == "ajar" and not (inn and card == "bed" and angle in ("window", "film"))):
        raise ValueError("该机位没有此动作")
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene
    camera = scene.objects[name]
    if scene.name != scene_name or camera.type != "CAMERA":
        raise ValueError("工程内场景或相机不符")
    if inn and card == "bed" and angle in {"story", "cut"}:
        if __package__:
            from .inn_hatch import dress
        else:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            try:
                from inn_hatch import dress
            finally:
                sys.path.pop(0)
        camera = dress(scene)[angle]
        scene.render.resolution_x, scene.render.resolution_y = 1456, 819
    scene.camera = camera
    if (angle == "plan" and drama == "xianjian_retake" and instance in {"yuhang", "yuhang_after"}
            and name == ("after_" if instance == "yuhang_after" else "") + card + "_plan"):
        set_inn_plan(camera, card, scene)
    if action == "open":
        hatch = scene.objects["暗板 · 提起（X 轴 −88°）"]
        hatch.rotation_euler.x = math.radians(-88)
        bpy.context.view_layer.objects.active = hatch
    elif action == "ajar":
        sash = scene.objects["卧 · 开窗 · 床尾 · 东扇"]
        sash.rotation_euler.z = math.radians(sash["外推角"])
        bpy.context.view_layer.objects.active = sash
    # Preview only. Neither the registered project nor the user's preferences are saved.
    if scene.render.engine == "CYCLES":
        bpy.context.preferences.use_preferences_save = False
        scene.cycles.preview_samples = 24
        scene.cycles.use_preview_denoising = True
        prefs = bpy.context.preferences.addons["cycles"].preferences
        if "OPTIX" in {a[0] for a in prefs.get_device_types(bpy.context)}:
            prefs.compute_device_type = "OPTIX"
            prefs.refresh_devices()
            if any(dev.type == "OPTIX" for dev in prefs.devices):
                for dev in prefs.devices:
                    dev.use = dev.type == "OPTIX"
                scene.cycles.device = "GPU"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            viewport = area.spaces.active
            viewport.camera = camera
            viewport.overlay.show_overlays = False
            viewport.region_3d.view_perspective = "CAMERA"
            viewport.region_3d.view_camera_zoom = 0
            if not bpy.app.background:
                viewport.shading.type = "RENDERED"
    bpy.context.view_layer.update()
    print("Camera", scene.name, scene.camera.name, action, len(scene.objects))


if __name__ == "__main__":
    open_on_camera(Path(__file__).resolve().parents[1], *sys.argv[sys.argv.index("--")+1:])
