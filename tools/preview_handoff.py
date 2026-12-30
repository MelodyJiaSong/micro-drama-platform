"""核验 AI Video 双模式预览的成片、逐镜提示词和待上传原件。只读，不调用生成服务。"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"image": "图片", "video": "视频", "audio": "音频"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,avg_frame_rate,nb_frames:format=duration",
        "-of", "json", str(path),
    ])
    return json.loads(raw)


def same_pixels(left, right):
    """Only for a designated original, never for assessing similarity or style."""
    return (left.size == right.size and
            left.convert("RGBA").tobytes() == right.convert("RGBA").tobytes())


def check_appearance(group, contract, local):
    """Compare actual upload with a separately frozen art choice, not the exporter's file list."""
    from PIL import Image
    gid = group["id"]
    files = [f for f in group["inputs"] if f["kind"] == "image" and f["role"].startswith("场景外观")]
    require(contract and len(files) == 1 and files[0]["tag"] == contract["tag"]
            and contract["tag"] in re.findall(r"@图片\d+", group["prefix"]),
            f"{gid} 缺少指定场景外观原图或槽位错误")
    path = local(contract["path"])
    actual = local(files[0]["path"])
    require(path != actual and digest(path) == contract["sha256"], f"{gid} 场景外观定稿已变更")
    with Image.open(path) as ref, Image.open(actual) as upload:
        require(getattr(ref, "n_frames", 1) == getattr(upload, "n_frames", 1) == 1 and same_pixels(ref, upload),
                f"{gid} 上传的场景外观与定稿图像不一致")
        for f in group["inputs"]:
            if f["role"].startswith(("场景主图", "机位位置图", "俯视站位图", "位置图")):
                with Image.open(local(f["path"])) as geometry:
                    require(not same_pixels(ref, geometry), f"{gid} 场景外观与空间图必须分开")


def appearance_approvals(path, manifest, gid):
    """An episode may lock the appearance for a layout independently of each exported pack."""
    choice = path.with_name("appearance.json")
    episode = next((d for d in path.parents if d.parent.name == "episodes"), None)
    layout = manifest.get("layoutSha256", "")
    registered = None
    if episode and re.fullmatch(r"[a-f0-9]{64}", layout):
        registered = episode / "_internal" / "appearance" / (layout + ".json")
    if registered and registered.is_file():
        require(not registered.is_symlink() and registered.resolve().is_relative_to(episode)
                and digest(registered) == manifest.get("appearanceSha256"),
                f"{gid} 未采用本集已锁定的场景外观清单")
    if "appearanceSha256" not in manifest and not choice.exists():
        return None
    require(choice.is_file() and digest(choice) == manifest.get("appearanceSha256"),
            f"{gid} 场景外观定稿清单未绑定或已变更")
    approved = json.loads(choice.read_text(encoding="utf8"))
    require(isinstance(approved, dict) and set(approved) == {r["shot"] for r in manifest["shots"]},
            f"{gid} 场景外观定稿未覆盖全部镜头")
    return approved


def spatial_files(g, local):
    """Keep calibrated, locally retained plates out of the upload manifest."""
    space = g["space"]
    retained = space.get("localReferences")
    if retained is None:
        return g["inputs"]
    gid = g["id"]
    require(space.get("purpose") == "camera-view" and space.get("calibration") and
            space.get("master", {}).get("wide") and len(g["shots"]) == 1 and
            any(f["role"].startswith("场景外观") for f in g["inputs"]),
            f"{gid} 本地留图须绑定已校准的空间、机位和正式场景外观")
    roles = {"本地机位": "机位位置图", "本地空景": "场景主图"}
    tags = [f["tag"] for f in retained]
    require(len(set(tags)) == len(tags) and set(tags) in ({"本地空景"}, set(roles)),
            f"{gid} 本地留图类型重复或无效")
    for f in retained:
        path = local(f["path"])
        require(f["kind"] == "image" and f["role"].startswith(roles[f["tag"]]) and
                "upload" not in path.parts and digest(path) == f["sha256"] and
                all(i["sha256"] != f["sha256"] for i in g["inputs"]),
                f"{gid} 本地留图失效或误入上传")
    return [*g["inputs"], *retained]


def check_camera_groups(groups, local, items=None):
    """核对 Blender 导出的机位记录与每个独立提交的对应关系。"""
    exports, cursor = {}, {}
    backgrounds, approvals = {}, {}
    wide_hashes = {}
    for group in groups:
        space = group.get("space") or {}
        if space.get("purpose") != "camera-view" and "calibration" not in space:
            continue
        gid = group["id"]
        require(space.get("purpose") == "camera-view" and space["mode"] == "image"
                and len(group["shots"]) == 1, f"{gid} 机位图须逐镜独立提交")
        key = space["place"]
        path = local(space["calibration"])
        if key not in exports:
            manifest = json.loads(path.read_text(encoding="utf8"))
            locked = appearance_approvals(path, manifest, gid)
            if locked is not None:
                approvals[key] = locked
            exports[key] = path, digest(path), manifest
            cursor[key] = 0
        source, stamp, manifest = exports[key]
        require(path == source and stamp == space["calibrationSha256"] and
                space["sha256"] == manifest["layoutSha256"], f"{gid} 校准记录或工程版本不符")
        shot = group["shots"][0]
        stage = shot["staging"]
        rows = manifest["shots"]
        index = cursor[key]
        require(index < len(rows), f"{gid} 缺少对应机位")
        row = rows[index]
        if key in approvals or any(f["role"].startswith("场景外观") for f in group["inputs"]):
            choice = approvals.get(key, {}).get(row["shot"])
            if choice and "byGroup" in choice:
                choice = choice["byGroup"].get(gid)
            check_appearance(group, choice, local)
        # Locked camera exports retain their original IDs. Resolve only an exact digest + group match.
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
        require(row["index"] == shot["item"] and camera_key == stage["key"]
                and row["camera"] == stage["camera"] and row["camera"].strip(),
                f"{gid} 镜号或机位错配")
        if items is not None:
            item = items[shot["item"] - 1]
            require(camera_key == item.get("key", item["shot"]), f"{gid} 机位与时间线错配")
        require(row["fixed"] == manifest["geometry"] and row["fixed"], f"{gid} 固定布景发生改变")
        require(len(row["eye"]) == len(row["target"]) == 3 and
                all(math.isfinite(x) for x in [*row["eye"], *row["target"], row["lens"]]) and
                row["eye"] != row["target"] and row["lens"] > 0, f"{gid} 相机参数无效")
        if index:
            require(rows[index - 1]["exit"] == row["enter"], f"{gid} 入镜状态未承接上镜")
        require(row["enter"] == row["view"] == row["exit"] or row["event"].strip(),
                f"{gid} 无表演依据的状态变化")
        require(row["contacts"] == stage["contacts"], f"{gid} 支撑声明与机位记录冲突")
        bound = spatial_files(group, local)
        refs = [f for f in bound if f["kind"] == "video" or
                f["role"].startswith(("位置图", "机位位置图", "俯视站位图", "白模视频"))]
        require(len(refs) == 1 and refs[0]["tag"] == stage["view"] and
                refs[0]["sha256"] == row["imageSha256"], f"{gid} 机位原图错配或混入其他空间参考")
        master = space.get("master") or {}
        if "wide" in manifest or "wide" in master or "backgroundSha256" in row:
            wide = manifest.get("wide") or {}
            overview = master.get("wide") or {}
            if overview.get("path") and overview["path"] not in wide_hashes:
                wide_hashes[overview["path"]] = digest(local(overview["path"]))
            require(overview.get("path") and wide.get("camera")
                    and wide.get("sha256") == wide_hashes[overview["path"]],
                    f"{gid} 广角总览缺失或版本不符")
            require(manifest.get("anchors") and manifest["anchors"] == master.get("anchors"),
                    f"{gid} 场景固定物与导出清单不符")
            bg = row.get("backgroundSha256")
            require(bg and master.get("view") == row["camera"]
                    and master.get("views", {}).get(row["camera"]) == bg
                    and any(f["tag"] == master.get("tag") and f["sha256"] == bg for f in bound),
                    f"{gid} 镜头背景与位置图未按同一机位导出")
            require(all(f["sha256"] != wide["sha256"] for f in group["inputs"]),
                    f"{gid} 广角总览仅供内部校准，不作本镜输入")
            camera = (tuple(row["eye"]), tuple(row["target"]), row["lens"])
            require(backgrounds.setdefault((key, bg), camera) == camera,
                    f"{gid} 不同机位复用了同一背景")
        cursor[key] += 1
    for key, (_, _, export) in exports.items():
        require(cursor[key] == len(export["shots"]), f"{key} 未逐镜覆盖校准清单")


def check_spatial(groups, local):
    """每次出镜单独绑定位置图或白模视频区间。"""
    layouts, last, used = {}, {}, {}
    layout_hashes = {}
    for g in groups:
        space = g.get("space") or {}
        place = space.get("place", "").strip()
        mode = space.get("mode")
        gid = g["id"]
        require(place and mode in ("image", "video"), f"{gid} 缺少场地或参考类型")
        layout = local(space["layout"])
        if layout not in layout_hashes:
            layout_hashes[layout] = digest(layout)
        sha = layout_hashes[layout]
        require(layout.suffix.lower() == ".blend" and layout.stat().st_size and
                sha == space["sha256"] == layouts.setdefault(place, sha), f"{gid} 布景版本不一致")
        refs = {f["tag"]: f for f in spatial_files(g, local)}
        for shot in g["shots"]:
            name = f"{gid} 第 {shot['item']} 镜"
            stage = shot.get("staging") or {}
            view = stage.get("view")
            ref = refs.get(view)
            pos = stage.get("positions", "").strip()
            require(ref and ref["kind"] == mode and (view == "本地机位" or
                    view in re.findall(r"@(?:图片|视频)\d+", shot["text"])),
                    f"{name} 未逐镜绑定位置图或白模视频")
            require(pos and pos in shot["text"], f"{name} 缺少本镜位置描述")
            path = local(ref["path"])
            spans = used.setdefault(ref["sha256"], [])
            if mode == "image":
                from PIL import Image
                require(re.search("位置图|俯视站位图", ref["role"]) and not spans, f"{name} 位置图缺失或跨镜重复")
                with Image.open(path) as picture:
                    picture.verify()
                if space.get("purpose") == "positions-only":
                    require("只取" in ref["role"] and "位置" in ref["role"] and
                            re.search(r"位置图.{0,6}只.{0,24}位置", g["prefix"]),
                            f"{name} 缺位置图用途说明")
                    with Image.open(path) as picture:
                        from PIL import ImageChops
                        r, green, b, alpha = picture.convert("RGBA").split()
                        require(alpha.getextrema() == (255, 255) and
                                ImageChops.difference(r, green).getbbox() is None and
                                ImageChops.difference(r, b).getbbox() is None and
                                r.getextrema()[0] != r.getextrema()[1],
                                f"{name} 纯位置图应为不透明的黑白示意图")
                spans.append(None)
            else:
                require(space.get("why", "").strip() and re.search("白模视频|走位预演", ref["role"]),
                        f"{name} 缺白模视频用途或动作依据")
                length = max((float(s.get("duration", 0)) for s in probe(path)["streams"]
                              if s["codec_type"] == "video"), default=0)
                a, b = stage.get("range", (0, 0))
                require(0 <= a < b <= length + .001 and all(b <= x or a >= y for x, y in spans),
                        f"{name} 白模视频区间无效或重复")
                spans.append((a, b))
            contacts = stage.get("contacts")
            require(isinstance(contacts, dict), f"{name} 缺接触记录")
            for actor, support in contacts.items():
                require(actor.strip() and support.strip(), f"{name} 接触记录为空")
                key = (place, actor)
                if key in last and last[key] != support:
                    change = stage.get("changes", {}).get(actor, "").strip()
                    require(change and change in shot["text"], f"{name} {actor} 无动作依据换支撑")
                last[key] = support


def check_scene_masters(groups, local):
    """同一场地的实传主图须来自同一组、同一布景，且与逐镜机位图分开。"""
    from collections import Counter
    from PIL import Image

    counts = Counter(g["space"]["place"].strip() for g in groups for _ in g["shots"])
    positions = {f["sha256"] for g in groups for f in g["inputs"]
                 if any(f["tag"] == shot["staging"]["view"] for shot in g["shots"])}
    common = {}
    for g in groups:
        space, gid = g["space"], g["id"]
        place = space["place"].strip()
        master = space.get("master")
        if isinstance(master, dict) and "wide" in master:
            require(space.get("purpose") == "camera-view" and space.get("calibration"),
                    f"{gid} 广角布景缺机位校准")
        files = [f for f in spatial_files(g, local) if f["role"].startswith("场景主图")]
        if counts[place] == 1 and "master" not in space and not files:
            continue
        require(isinstance(master, dict) and len(files) == 1, f"{gid} 缺少唯一的场景主图 Master")
        ref = files[0]
        tag, views, anchors = master.get("tag"), master.get("views"), master.get("anchors")
        require(ref["kind"] == "image" and ref["tag"] == tag
                and (tag == "本地空景" or tag in re.findall(r"@图片\d+", g["prefix"]))
                and ref["sha256"] not in positions, f"{gid} 主图须在公共提示中单独引用，不能代替机位图")
        require(master.get("layoutSha256") == space["sha256"], f"{gid} 主图与布景版本不符")
        require(isinstance(views, dict) and all(k.strip() and isinstance(v, str)
                and re.fullmatch(r"[a-f0-9]{64}", v) for k, v in views.items())
                and isinstance(master.get("view"), str)
                and views.get(master["view"]) == ref["sha256"], f"{gid} 主图视图与上传原件不符")
        require(isinstance(anchors, list) and anchors
                and all(isinstance(a, str) and a.strip() for a in anchors)
                and len(set(anchors)) == len(anchors), f"{gid} 主图缺少固定物标识或有重复")
        signature = (master["layoutSha256"], views, sorted(anchors))
        require(common.setdefault(place, signature) == signature, f"{gid} 同场地的主图集或固定物不一致")
        with Image.open(local(ref["path"])) as image:
            image.verify()


def trial_versions(groups):
    ids = {g["id"] for g in groups}
    for i, g in enumerate(groups):
        for variant in g.get("alternatives", []):
            gid = variant["id"]
            require(gid not in ids and gid.strip() and not variant.get("alternatives")
                    and variant["seconds"] == g["seconds"] and len(variant["shots"]) == len(g["shots"]) == 1,
                    f"{gid} 同镜试拍必须唯一、等时且只覆盖原镜头")
            ids.add(gid)
            a, b = g["shots"][0], variant["shots"][0]
            require(a["item"] == b["item"] and a["staging"]["key"] == b["staging"]["key"] and
                    a["staging"]["camera"] == b["staging"]["camera"] and
                    variant["space"]["calibrationSha256"] == g["space"]["calibrationSha256"],
                    f"{gid} 试拍偏离原机位或时间线")
            yield i, variant


def check(data, root=ROOT, *, spatial=False, require_schema=False):
    # Each invocation reopens its inputs. Variants share only unchanged files within one check.
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def local(name):
        p = (root / name).resolve()
        require(p.is_relative_to(root) and p.is_file(), f"原件缺失或不在工作区 {name}")
        return p

    return _check(data, root, spatial, local, require_schema)


def _check(data, root, spatial, local, require_schema=False):
    plan = data["seedance"]
    board = not data.get("video") and bool(data.get("audio"))
    movie = local(data["audio" if board else "video"])
    if __package__:
        from .production_checklist import is_drama_path
    else:
        from production_checklist import is_drama_path
    drama = require_schema or is_drama_path(movie.relative_to(root))
    if drama:
        if __package__:
            from .seedance_schema import require_compiled
        else:
            from seedance_schema import require_compiled
        require_compiled(plan)
    require(digest(movie) == data["sha256"] == plan["cutSha256"], "成片与生成资料版本不符")
    if "storyboardSchema" in data:
        if __package__:
            from .seedance_schema import require_storyboard
        else:
            from seedance_schema import require_storyboard
        require_storyboard(data)
    require(plan["model"].strip() and plan["format"].strip(), "缺少目标模型或规格")
    duration = data["duration"]
    streams = probe(movie)
    if "storyboardSchema" in data:
        from fractions import Fraction
        track = next(s for s in streams["streams"] if s["codec_type"] == "video")
        require(Fraction(track["avg_frame_rate"]) == data["fps"] and
                int(track["nb_frames"]) == duration * data["fps"], "故事板视频帧数或帧率不符")
    require(abs(float(streams["format"]["duration"]) - duration) <= .1, "成片时长与记录不符")
    for kind in (("audio",) if board else ("video", "audio")):
        require(any(s["codec_type"] == kind and float(s.get("duration", 0)) >= duration - .1
                    for s in streams["streams"]), f"缺少完整 {kind} 轨")
    items = data["items"]
    chapters = {c["id"] for c in data["chapters"]}
    review = {data["sha256"]}
    last = 0
    for n, item in enumerate(items, 1):
        require(item["chapter"] in chapters and item["shot"].strip(), f"第 {n} 镜无场镜编号")
        require(abs(item["t"] - last) <= .001 and item["end"] > item["t"], f"第 {n} 镜时间断开或重叠")
        last = item["end"]
        if item.get("referenceUse") in ("review-only", "preview-only"):
            for row in [item, *item.get("frames", [])]:
                for key in ("image", "video", "original"):
                    if row.get(key):
                        review.add(digest(local(row[key])))
    require(items and abs(last - duration) <= .1, "镜头未覆盖全片")
    groups = plan["groups"]
    if drama:
        if __package__:
            from .asset_registry import check_pointers
        else:
            from asset_registry import check_pointers
        owner = root.joinpath(*movie.relative_to(root).parts[:2])
        episode = next((p for p in movie.parents if p.parent == owner / "episodes"), None)
        check_pointers(root, owner, groups, episode=episode)
    variants = list(trial_versions(groups))
    if variants:
        originals = [{k: v for k, v in g.items() if k != "alternatives"} for g in groups]
        for i, variant in variants:
            alt = originals.copy()
            alt[i] = variant
            _check({**data, "seedance": {**plan, "groups": alt}}, root, True, local, require_schema)
    order = [s["item"] for g in groups for s in g["shots"]]
    require(order == list(range(1, len(items) + 1)), "镜头缺漏、重复或顺序错误")
    require(len({g["id"] for g in groups}) == len(groups), "生成组编号重复")
    paths = set()
    for g in groups:
        gid = g["id"]
        shots = g["shots"]
        require(gid.strip() and g["title"].strip() and shots and all(s["text"].strip() for s in shots),
                f"{gid} 组名或逐镜 Prompt 为空")
        span = items[shots[-1]["item"] - 1]["end"] - items[shots[0]["item"] - 1]["t"]
        require(math.isfinite(g["seconds"]) and g["seconds"] >= span - .001, f"{gid} 生成时长不足")
        prompt = "\n".join([g["prefix"], *(s["text"] for s in shots), g["suffix"]])
        txt = local(g["promptPath"])
        require(txt.read_bytes() == prompt.encode("utf8") and digest(txt) == g["promptSha256"],
                f"{gid} Prompt 与拟提交原文不符")
        inputs = g["inputs"]
        require(bool(inputs) != (g.get("textOnly") is True), f"{gid} 未提供原件或纯文本标记有误")
        by_kind = dict.fromkeys(KINDS, 0)
        tags, listed = set(), set()
        folder = txt.parent / "upload"
        for f in inputs:
            path = local(f["path"])
            require(drama or path.parent == folder and path not in paths, f"{gid} 文件归属或重复登记错误 {path}")
            paths.add(path)
            if not drama:
                listed.add(path)
            role = f["kind"]
            by_kind[role] += 1
            require(f["tag"] == f"@{KINDS[role]}{by_kind[role]}" and f["name"].strip() and f["role"].strip(),
                    f"{gid} 标签、顺序或用途有误 {path.name}")
            tags.add(f["tag"])
            sha = digest(path)
            require(sha not in review, f"{gid} 误用了仅供审看的画面 {path.name}")
            require(sha == f["sha256"] and path.stat().st_size == f["bytes"] > 0,
                    f"{gid} 拟上传文件已变化 {path.name}")
        require(tags == set(re.findall(r"@(?:图片|视频|音频)\d+", prompt)), f"{gid} Prompt 引用与原件不符")
        if not drama:
            require(listed == {p for p in folder.rglob("*") if p.is_file()}, f"{gid} 上传目录与清单不一致")
    if board or spatial or drama or any("space" in g for g in groups):
        check_spatial(groups, local)
        check_camera_groups(groups, local, items)
        check_scene_masters(groups, local)
    if board:
        for g in groups:
            refs = {f["tag"]: f for f in g["inputs"]}
            for shot in g["shots"]:
                item = items[shot["item"] - 1]
                ref = refs.get(shot["staging"]["view"])
                if ref is None:
                    ref = next((r for r in g["space"].get("localReferences", [])
                                if r["tag"] == shot["staging"]["view"]), None)
                require(ref, f"{item['shot']} 缺少位置参考")
                key = "image" if ref["kind"] == "image" else "video"
                require(local(item[key]) == local(ref["path"]), f"{item['shot']} 审看与拟提交方案的位置参考不符")
    extras = f"另验 {len(variants)} 组同镜试拍。" if variants else ""
    return f"{len(items)} 镜，{len(groups)} 组，{len(paths)} 份原件，{duration:.2f} 秒。{extras}仅核验文件与映射，需另行审听和试看。"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path, help="含 preview.json 的目录")
    parser.add_argument("--spatial", action="store_true", help="强制逐镜验证空间参考，ai_videos 下默认启用")
    parser.add_argument("--boards", action="store_true", help="只核对既有音轨与逐镜位置参考，不能代替成片验收")
    parser.add_argument("--for-generation", action="store_true", help="核验短剧新批次每份图像和视频的用途")
    args = parser.parse_args()
    try:
        filename = "audio_preview.json" if args.boards else "preview.json"
        data = json.loads((args.preview / filename).read_text(encoding="utf-8"))
        require(bool(data.get("video")) != args.boards, "审看模式与文件不符")
        source = (args.preview / filename).resolve()
        sys.path.insert(0, str(ROOT))
        from tools.production_checklist import is_drama_path
        strict = args.for_generation and is_drama_path(source.relative_to(ROOT))
        if strict:
            from tools.visual_usage import VisualUsage
            VisualUsage(ROOT, source, data).check()
        print(check(data, spatial=args.spatial or strict, require_schema=strict))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, subprocess.CalledProcessError) as e:
        sys.exit(f"Preview 未就绪，{e}")
