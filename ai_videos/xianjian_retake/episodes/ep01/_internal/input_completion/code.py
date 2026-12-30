from pathlib import Path
def edit(p,*pairs):
 p=Path(p);s=p.read_text('utf8')
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b,1)
 p.write_text(s,'utf8',newline='\n')
ui=Path('projects/ai_video_management/apps/ui/src')
if __name__=='__main__':
 edit('tools/scene_assets.py',('import json','import json\nfrom typing import Literal'),('    episode: ID','    numbering: Literal["local-v1"] | None = None\n    episode: ID'),('        keys = set()','        keys = set()\n        counts = {}'),('            number =','''            if self.numbering:
                counts[scene.part] = counts.get(scene.part, 0) + 1
                if key != f"{scene.part}_s{counts[scene.part]}" or any(
                        shot.id != f"st{i}" for i, shot in enumerate(scene.shots, 1)):
                    raise ValueError(f"{key} 每集场次、每场镜号须从 1 连续排列")
            number ='''),('    return doc','''    if not doc.numbering and (episode / "_internal/scene_shots/numbering.json").exists():
        raise ValueError("缺少本集编号规则")
    return doc'''),('    variant = data','''    if key.startswith(scene.part+"_") and (folder/"numbering.json").exists():
        for edition in data.get("variants",[data]):
            if any(row["id"] != f"st{i}" for i,row in enumerate(edition["shots"],1)):
                raise ValueError(f"{key} 版本镜号不连续")
    variant = data'''),('if sorted(expected) != sorted(actual):','if sorted(expected) != sorted(actual) or (doc.numbering and expected != actual):'))
 edit('tools/seedance_audit.py',('        if actual != expected:', '''        if doc.numbering and (
                len(items) != len(expected)
                or [g["id"] for g in plan["groups"]] != [key+"_"+st for st in expected]
                or any(len(g["shots"]) != 1 or g["shots"][0]["part"] != scene.part
                       or g["shots"][0]["item"] != i for i,g in enumerate(plan["groups"],1))):
            raise ValueError("输入须按分集、本场镜序逐镜绑定")
        if actual != expected:'''))
 edit('tools/preview_handoff.py',('        require(row["index"] == shot["item"] and row["shot"] == stage["key"]','''        # Locked camera exports retain their original IDs. Resolve only an exact digest + group match.
        camera_key = row["shot"]
        if camera_key != stage["key"]:
            for parent in path.parents:
                if parent.name == "previews":
                    mapping = parent.parent / "_internal/scene_shots/numbering.json"
                    if mapping.is_file():
                        local_id = json.loads(mapping.read_bytes())["cameras"].get(stamp, {}).get(camera_key)
                        if local_id == gid == shot.get("part", "") + "_" + stage["key"]:
                            camera_key = stage["key"]
                    break
        require(row["index"] == shot["item"] and camera_key == stage["key"]'''),('require(row["shot"] == item.get','require(camera_key == item.get'))
 edit('projects/ai_video_management/apps/api/routes/video_review__route.py',('    registered = set(choices)','    aliases = {}\n    registered = set(choices)'),('        for key, record in doc.scenes.items():','''        if doc.numbering:
            prefix = f"{doc.drama}/{doc.episode}/"
            choices = [name for name in choices if not name.startswith(prefix)]
            mapping = json.loads((episode / "_internal/scene_shots/numbering.json").read_bytes())
            for old, entry in mapping["aliases"].items():
                aliases[prefix + old] = prefix + entry["part"] + "_" + entry["scene"]
        for key, record in doc.scenes.items():'''),('    selected = scene or','    selected = aliases.get(scene, scene) or'),('    from tools import scene_assets','    import json\n    from tools import scene_assets'))

