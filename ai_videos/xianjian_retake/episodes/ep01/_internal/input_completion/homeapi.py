from code import *
p='projects/ai_video_management/apps/api/routes/video_review__route.py'
edit(p,('import hmac','import hmac\nfrom functools import lru_cache'),("@router.get('/api/asset-library')",'''@lru_cache(maxsize=16384)
def _matches(path, size, mtime, ctime, expected):
    # UI only. The production gate always verifies bytes from disk.
    from tools.asset_registry import digest
    return digest(path) == expected


def _file_state(item):
    try:
        root = review.ROOT.resolve()
        path = (root / item.path).resolve()
        base = root.joinpath(*item.path.split("/")[:2]).resolve()
        if not base.is_relative_to(root) or not path.is_relative_to(base):
            return "invalid"
        stat = path.stat()
        return "ready" if _matches(path, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, item.sha256) else "invalid"
    except FileNotFoundError:
        return "missing"
    except (ValueError, OSError):
        return "invalid"


@router.get('/api/asset-library')'''),('''        for item in reg.assets:
            if item.status in ("current", "source"):
                verify_file(review.ROOT, item)
        result = reg.model_dump(exclude_none=True)''','''        result = reg.model_dump(exclude_none=True)
        for entry, item in zip(result["assets"], reg.assets):
            entry["fileState"] = _file_state(item)'''),('    verify_file(review.ROOT,table[env.master.id])',''),('''            verify_file(review.ROOT,item)
            return dict(path=item.path,sha256=item.sha256)''','''            return dict(id=item.id,path=item.path,sha256=item.sha256,fileState=_file_state(item))'''),('''        room=json.loads((review.ROOT/layout["path"]).read_bytes())[card]
        projects[state.instance]=dict(title=building.title,state=building.state,
            coords=room["anchors"],span=room["views"]["plan"]["span"],''','''        coords, span = {}, 0
        if layout["fileState"] == "ready":
            try:
                room = json.loads((review.ROOT/layout["path"]).read_bytes())[card]
                span = float(room["views"]["plan"]["span"])
                coords = room["anchors"]
            except (ValueError, TypeError, KeyError, OSError):
                layout["fileState"] = "invalid"
        projects[state.instance]=dict(title=building.title,state=building.state,
            coords=coords,span=span,layout=layout,missing=state.gaps(),status=state.status,'''),('registry, verify_file\n    roots','registry\n    roots'),('registry, verify_file\n\n    owners','registry\n\n    owners'))
edit('tools/asset_registry.py',('''"俯视布局"],Link]
    materials: list[Label]
    anchors: list[Label]''','''"俯视布局"],Link] = Field(min_length=5, max_length=5)
    materials: list[Label] = Field(min_length=1)
    anchors: list[Label] = Field(min_length=1)'''))
from tools.scene_assets import EpisodeAssets,PlateReceipt,MotionRecord
import json
for n,t in [('scene-assets',EpisodeAssets),('plate-receipt',PlateReceipt),('motion-record',MotionRecord)]:
 Path('tools/schemas/'+n+'.schema.json').write_text(json.dumps(t.model_json_schema(),ensure_ascii=False,indent=2)+'\n','utf8')

