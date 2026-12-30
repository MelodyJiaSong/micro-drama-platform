"""Run in Blender 5.2 on an isolated browser download, with offline mode and autoexec disabled."""
import json
import sys
from collections import Counter
from hashlib import sha256
from mathutils import Vector
from pathlib import Path
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
for target in args:
    doc = Path(target)
    cfg = json.loads(doc.read_text("utf8"))
    blend = doc.parent / cfg["download"]
    report = {"engine": bpy.app.version_string, "offline": not bpy.app.online_access, "errors": []}
    try:
        if bpy.app.version[:2] != (5, 2) or not report["offline"]:
            raise RuntimeError("Requires Blender 5.2 offline")
        if "FINISHED" not in bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False, use_scripts=False):
            raise RuntimeError("Blender did not open the downloaded .blend")
        scene = bpy.context.scene
        report.update(file=bpy.data.filepath, scene=scene.name, objects=len(scene.objects),
                      meshes=len(bpy.data.meshes), materials=len(bpy.data.materials),
                      units=scene.unit_settings.system, metres=scene.unit_settings.scale_length,
                      cameras=sorted(o.name for o in scene.objects if o.type == "CAMERA"),
                      libraries=[dict(name=lib.name, path=lib.filepath, sha256=sha256(lib.packed_file.data).hexdigest() if lib.packed_file else None) for lib in bpy.data.libraries],
                      missing=[data.name for data in bpy.data.all_ids if data.is_missing],
                      linked_unpacked=[data.name for data in bpy.data.all_ids if data.library and not data.library.packed_file],
                      packed=[], unpacked=[], undecodable=[])
        # Imported local data can retain an origin path. Match each occurrence,
        # and count it separately only if the block is local and present.
        raw = Counter(str(Path(p).resolve()) for p in bpy.utils.blend_paths(absolute=True, packed=False) if p)
        weak, kinds = Counter(), Counter()
        for data in bpy.data.all_ids:
            ref = data.library_weak_reference
            if ref and not data.library and not data.is_missing:
                weak[str(Path(bpy.path.abspath(ref.filepath)).resolve())] += 1
                kinds[data.bl_rna.identifier] += 1
        report.update(raw_paths=raw, local_origins=weak, origin_types=kinds, external=raw-weak,
                      missing_file_check=sorted(bpy.ops.file.report_missing_files()))
        for im in bpy.data.images:
            if im.source in ("FILE","MOVIE","SEQUENCE","TILED"):
                report["packed" if im.packed_file else "unpacked"].append(im.name)
                if not all(im.size):
                    report["undecodable"].append(im.name)
        report["modules"] = cfg["modules"]
        if sorted(str(lib["sha256"]) for lib in report["libraries"]) != sorted(x["sha256"] for x in cfg["modules"]):
            report["errors"].append("Packed modules differ from source fingerprints")
        for key in ("external","missing","linked_unpacked","unpacked","undecodable"):
            if report[key]:
                report["errors"].append(key)
        if not (report["meshes"] and report["materials"] and report["objects"] and
                report["units"] == "METRIC" and abs(report["metres"]-1)<1e-6):
            report["errors"].append("Model is empty or units differ from expected")
        if scene.name != cfg["scene"] or len(bpy.data.scenes) != 1:
            report["errors"].append("Opening scene differs from registry")
        report["checked"] = {}
        for key, camera in cfg["cameras"].items():
            checks = dict(default=camera in report["cameras"], views={}, anchors=0)
            if not checks["default"]:
                report["errors"].append(f"Missing {key} camera {camera}")
            for angle, view in cfg["layout"][key]["views"].items():
                cam = scene.objects.get(view["camera"])
                good = cam is not None and cam.type=="CAMERA"
                if good:
                    dist = (cam.matrix_world.translation-Vector(view["eye"])).length
                    good = dist < 0.002
                    if view.get("span") is not None:
                        good = good and abs(cam.data.ortho_scale-view["span"])<0.002
                    else:
                        good = good and abs(cam.data.lens-view["lens"])<0.002
                checks["views"][angle] = good
                if not good:
                    report["errors"].append(f"{key} {angle} camera missing or placement/lens mismatch")
            for label, (name,*_) in cfg["layout"][key]["anchors"].items():
                if scene.objects.get(name) is None:
                    report["errors"].append(f"{key} {label} anchor missing {name}")
                else:
                    checks["anchors"] += 1
            report["checked"][key] = checks
        report["project_sha256"] = sha256(blend.read_bytes()).hexdigest()
        if report["project_sha256"] != cfg["sha256"]:
            report["errors"].append("download checksum changed")
        bpy.ops.wm.read_factory_settings(use_empty=True)
    except Exception as exc:
        report["errors"].append(repr(exc))
    doc.with_name("blender.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    print("CHECKED",blend.name,report["errors"],flush=True)
