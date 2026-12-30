from code import *
p=Path('projects/ai_video_management/apps/api/routes/video_review__route.py')
edit(p,('    table = {item.id:item for item in reg.assets}\n    def file(ref):','''    return project_sites(reg)


def project_sites(reg):
    table = {item.id:item for item in reg.assets}
    def file(ref):'''),('''    env = reg.environments.get(card)
    if not env:
        return {}
    table = {asset.id:asset for asset in reg.assets}

    shots = []
    for file in sorted(owner.glob("episodes/*/_internal/scene_assets.json")):
        doc = scene_assets.load(file.parents[1])
        for key,scene in doc.scenes.items():''','''    docs = [scene_assets.load(f.parents[1]) for f in sorted(owner.glob("episodes/*/_internal/scene_assets.json"))]
    return project_home(owner, reg, docs, card)


def project_home(owner, reg, docs, card):
    drama = owner.name
    env = reg.environments.get(card)
    if not env:
        return {}
    table = {asset.id:asset for asset in reg.assets}
    shots = []
    for doc in docs:
        for key,scene in doc.scenes.items():'''))
(p.parent.parent/'environment_preview.py').write_text('''"""Export the same read-only projection for preview servers without the tree route."""
import json
import argparse
from pathlib import Path
from datetime import datetime
from tools import asset_registry, scene_assets, video_review
from apps.api.routes.video_review__route import project_home, project_sites


def export(drama: str):
    root = video_review.ROOT / "ai_videos"
    owner = next(p for p in root.iterdir() if p.is_dir() and p.name == drama)
    source = owner / asset_registry.CATALOG
    stamp = asset_registry.digest(source)
    reg = asset_registry.registry(owner)
    docs = [scene_assets.load(p.parents[1]) for p in owner.glob("episodes/*/_internal/scene_assets.json")]
    dest = owner / "_internal/environment_preview"
    dest.mkdir(exist_ok=True)
    (dest / ".gitignore").write_text("*\\\\n", "utf8")

    def put(name, data):
        tmp = dest / (name+".tmp")
        tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":")), "utf8")
        tmp.replace(dest / name)

    for card in reg.environments:
        put(card+".json",dict(**project_home(owner,reg,docs,card), snapshot=stamp))
    sites = project_sites(reg)
    if stamp != asset_registry.digest(source):
        raise ValueError("资产库在导出时更新，请重新导出")
    put("index.json", dict(sites=sites,snapshot=stamp,time=datetime.now().strftime("%m-%d %H:%M")))
    print(len(sites),len(reg.buildings),len(reg.environments))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("drama")
    export(parser.parse_args().drama)
''','utf8')

