# -*- coding: utf-8 -*-
"""分集、场和镜的唯一读取入口。以主版镜序、逐镜选包和正式输入绑定为准。

分镜文件归档于 _internal/scene_shots，选包表给出 productionKey。
实拍条和本机走位资料放在 scenes/<分集_场>/shots/<镜号>/。
"""
from __future__ import annotations

import json
import hashlib
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from projects.ai_video_management.libs.common.asset_group import character_dirs  # noqa: E402
WORKFLOW = "workflow.json"
SETTINGS = "2_世界观人设"
KEY_RE = re.compile(r"^([cm])(\d+)(?:-(\d+))?$")          # c1、c1-1、m7

# 颜色名 → RGB（0–255）。名字与 tools/previz/build_previz.py 的 COLORS 同名同色，previz 人偶与 overhead 圆点一致。
# 绿幕前不用绿色人偶：与背景同色，读不出轮廓（previz 背景就是绿幕）。
FIGURE_RGB = {
    "蓝": (26, 77, 230), "黄": (230, 204, 26), "红": (217, 26, 26), "橙": (242, 115, 13), "紫": (140, 38, 217),
    "青": (26, 204, 204), "粉": (242, 115, 166), "白": (230, 230, 230), "褐": (102, 66, 33), "灰": (89, 89, 97),
    "绿": (26, 191, 38),
}
FALLBACK = ("蓝", "黄", "红", "橙", "紫", "青", "粉", "白", "褐")


class ShotError(Exception):
    pass


def drama_root(path: Path) -> Path:
    for d in (path, *path.parents):
        if d.parent.name == "episodes" and (d / "_internal/scene_assets.json").is_file():
            return d.parent.parent
        if (d / "_internal/asset_registry.json").is_file():
            return d
    raise ShotError(f"{path} 找不到已登记的分集或剧级资产库")


def is_episode_shot(shot_dir: Path) -> bool:
    """新布局：…/episodes/epNN/scenes/<分集_场>/shots/stN。"""
    p = shot_dir.resolve()
    return (re.fullmatch(r"st\d+", p.name) is not None and p.parent.name == "shots"
            and re.fullmatch(r"[A-Za-z0-9_-]+_s[1-9]\d*", p.parent.parent.name) is not None and p.parents[2].name == "scenes"
            and re.fullmatch(r"ep\d+", p.parents[3].name) is not None)


def settings(drama: Path) -> dict:
    if not (drama / WORKFLOW).is_file():
        return {}
    data = json.loads((drama / WORKFLOW).read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def _formal_inputs(ep: Path, key: str, scene, root: Path, *, navigation: bool) -> tuple[dict, list[Path]]:
    """Project the same bound file as seedance_audit. An unbound draft cannot grant a release."""
    def original(path, expected):
        blob = path.read_bytes()
        if hashlib.sha256(blob).hexdigest() != expected:
            raise ValueError(f"{key} 正式输入文件或提示词版本已变化")
        return blob

    binding = ep / "_internal/scene_reviews" / key / "shot_inputs.json"
    if not binding.resolve().is_relative_to(ep):
        raise ValueError(f"{key} 正式输入绑定越界")
    if not binding.exists():
        return {}, []
    link = json.loads(binding.read_bytes())
    source = (root / link["source"]).resolve()
    if (not source.is_relative_to(ep) or not source.is_relative_to((ep / "previews").resolve())
            or source.name not in {"preview.json", "audio_preview.json"}):
        raise ValueError(f"{key} 正式输入文件或版本不符")
    inputs = json.loads(original(source, link["sha256"]))
    groups = inputs["seedance"]["groups"]
    expected = [shot.productionKey for shot in scene.shots]
    if ([g["id"] for g in groups] != expected or
            [(i["chapter"], i["shot"]) for i in inputs["items"]] !=
            [(key.removeprefix(scene.part + "_"), shot.id) for shot in scene.shots]):
        raise ValueError(f"{key} 正式输入与主版镜序不一致")
    files = [binding, source]
    mapped = {}
    for pos, group in enumerate(groups, 1):
        for entry in [group, *group.get("alternatives", [])]:
            prompt = (root / entry["promptPath"]).resolve()
            if (not prompt.is_relative_to(source.parent) or prompt.suffix.lower() != ".txt"
                    or len(entry["shots"]) != 1 or entry["shots"][0]["part"] != scene.part
                    or entry["shots"][0]["item"] != pos or len(entry["promptSpec"]["shots"]) != 1):
                raise ValueError(f"{key} Prompt 原文或分集不符")
            content = original(prompt, entry["promptSha256"])
            if navigation and entry is group:
                group = {**group, "originalText": content.decode("utf-8"),
                         "promptPath": prompt.relative_to(root).as_posix()}
            files.append(prompt)
        mapped[group["id"]] = group
    return mapped, files


def _selected_shot(row, selection, by_package, assets, group, fps):
    """Read the primary storyboard and enrich it with the exact selected package and prompt."""
    spec = dict(row)
    cast, cards = {}, {}
    for name, pack_id in selection.characterPackages.items():
        pack = by_package.get(pack_id)
        if not pack or pack.character != name:
            raise ValueError(f"{selection.productionKey} 人物与选包不符：{name} {pack_id}")
        cast[pack.characterId] = name
        card = getattr(pack, "card", None)
        cards[pack.characterId] = dict(package=pack.id, version=pack.version,
                                       path=assets[card.id].path if card else None,
                                       sha256=card.sha256 if card else None)
    spec.update(id=selection.id, cast=list(cast), cast_names=cast, cast_cards=cards,
                characterPackages=selection.characterPackages,
                environment=selection.environment.home, productionKey=selection.productionKey)
    spec.setdefault("action", row.get("detail") or row.get("title", ""))
    spec.setdefault("dialogue", row.get("subtitle", ""))
    if fps and "start" in row and "end" in row:
        spec.setdefault("duration", round((row["end"] - row["start"]) / fps, 3))
    if group:
        if "originalText" in group:
            spec["promptText"] = group["originalText"]
        shot = group["promptSpec"]["shots"][0]
        beats = "\n".join(f"{b['startMs'] / 1000:g}–{b['endMs'] / 1000:g}秒 {b['movement']} {b['action']}"
                          for b in shot["beats"])
        spec.update(duration=group["seconds"], promptPath=group["promptPath"], inputs=group["inputs"],
                    alternatives=group.get("alternatives", []), blocking=shot["positions"], beats=beats,
                    camera=shot["camera"], lighting=shot["light"],
                    promptDialogue=[f"{r['speaker']}：{r['words']}" for r in shot["dialogue"]])
    return spec


def scene_index(ep: Path):
    from tools import scene_assets

    ep = ep.resolve()
    for path in [ep / scene_assets.FILE, ep / "_internal/scene_shots",
                 ep / "_internal/scene_shots/index.json", ep / "_internal/scene_shots/series.json"]:
        if not path.resolve().is_relative_to(ep):
            raise ValueError("分集索引超出本集目录")
    doc = scene_assets.load(ep)
    scene_assets.check_coverage(ep, doc)
    return doc


def read_episode(ep: Path, selected: list[str] | None = None, *, root: Path = REPO,
                 navigation: bool = False, include_inputs: bool = True) -> dict:
    """Return the primary timeline with exact bindings. Navigation never grants production approval."""
    from tools import asset_registry, scene_assets

    ep = ep.resolve()
    doc = scene_index(ep)
    order = list(doc.scenes)
    scenes, files, problems = {}, {}, {}
    wanted = set(order if selected is None else selected)
    if not wanted or wanted - doc.scenes.keys():
        raise ValueError("审查范围必须是已登记的分集场号：" + "、".join(sorted(wanted - doc.scenes.keys())))
    packages, assets = {}, {}
    if any(shot.characterPackages for key in wanted for shot in doc.scenes[key].shots):
        read_registry = asset_registry.navigation_registry if navigation else asset_registry.registry
        owner = ep.parent.parent
        if not (owner / asset_registry.CATALOG).resolve().is_relative_to(owner):
            raise ValueError("资产登记越界")
        reg = read_registry(owner)
        packages = {p.id: p for p in reg.packages}
        assets = {a.id: a for a in reg.assets}
    series_file = ep / "_internal/scene_shots/series.json"
    series_index = json.loads(series_file.read_bytes()) if series_file.is_file() else None
    for key in order:
        if key not in wanted:
            continue
        scene = doc.scenes[key]
        sheet = scene_assets.check_sheet(ep, key, scene, series_index=series_index)
        primary = sheet.get("variants", [sheet])[0]
        groups, sources = {}, []
        if include_inputs:
            try:
                groups, sources = _formal_inputs(ep, key, scene, root, navigation=navigation)
            except (OSError, KeyError, IndexError, TypeError, ValueError) as exc:
                if not navigation:
                    raise
                problems[key] = f"正式输入不可用。{exc}"
        files[key] = [ep / "_internal/scene_shots" / scene.sheet, *sources]
        shots = [_selected_shot(row, shot, packages, assets, groups.get(shot.productionKey), sheet.get("fps"))
                 for row, shot in zip(primary["shots"], scene.shots, strict=True)]
        scenes[key] = dict(id=key, title=scene.title, location=primary.get("location", scene.stage.instance),
                           time=primary.get("time", ""), purpose=primary.get("purpose", scene.title),
                           selection=scene.model_dump(mode="json"), shots=shots)
    return {"scenes": scenes, "order": order, "sources": files, "problems": problems}


def episode_shot(shot_dir: Path) -> dict:
    p = shot_dir.resolve()
    if not is_episode_shot(p):
        raise ShotError(f"{p} 缺分集、场号或镜号")
    ep, sid = p.parents[3], p.parent.parent.name
    scene = read_episode(ep, [sid])["scenes"][sid]
    for shot in scene["shots"]:
        if shot["id"] == p.name:
            return dict(key=shot["productionKey"], ep_dir=ep, scene=scene, shot=shot)
    raise ShotError(f"未登记镜头 {sid}/{p.name}")


def episode_shot_dirs(ep_dir: Path) -> list[Path]:
    """按主版顺序列出所有已登记镜头，尚未创建的目录也列出。"""
    return [ep_dir / "scenes" / key / "shots" / shot.id
            for key, scene in scene_index(ep_dir).scenes.items() for shot in scene.shots]


def _child(parent: Path, prefix: str) -> Path | None:
    hits = sorted(d for d in parent.iterdir() if d.is_dir() and d.name.startswith(prefix + "_")) if parent.is_dir() else []
    return hits[0] if len(hits) == 1 else None


def card_dir(drama: Path, asset_key: str) -> Path:
    """`c1-1` / `c1` / `m7` → 人物卡目录（c1_Aaron）。"""
    m = KEY_RE.match(asset_key)
    if not m:
        raise ShotError("出场人物键 %s 不是 c1 / c1-1 / m7 这样的资产键" % asset_key)
    root = drama / SETTINGS / "characters"           # 人物 c* 与怪物 m* 的卡都在 characters/（可再分一层分组）
    prefix = "%s%s_" % (m.group(1), m.group(2))
    hits = [d for d in character_dirs(root) if d.name.startswith(prefix)]
    card = hits[0] if len(hits) == 1 else None
    if card is None:
        raise ShotError("找不到人物卡 %s%s_*（在 %s）" % (m.group(1), m.group(2), root.relative_to(drama)))
    return card


def asset_dir(drama: Path, asset_key: str) -> Path:
    """`c1-1` → 换装阶段目录；`c14` → 人物卡目录。"""
    card = card_dir(drama, asset_key)
    if "-" not in asset_key:
        return card
    sub = _child(card, asset_key)
    if sub is None:
        raise ShotError("人物卡 %s 下找不到换装阶段 %s_*" % (card.name, asset_key))
    return sub


def front_image(drama: Path, asset_key: str) -> Path:
    """人物参考图：正面全身单人图（不用三视图合图——模型会把合图读成几个人）。"""
    d = asset_dir(drama, asset_key)
    for p in (d / ("%s_front.png" % asset_key), d / "views" / ("%s_front.png" % d.name)):
        if p.is_file():
            return p
    raise ShotError("%s 没有正面全身图（%s_front.png 或 views/%s_front.png）" % (asset_key, asset_key, d.name))


def voice_sample(drama: Path, asset_key: str) -> Path | None:
    card = card_dir(drama, asset_key)
    p = card / "views" / ("%s_audio.mp3" % card.name)
    return p if p.is_file() else None


def display_name(drama: Path, asset_key: str) -> str:
    """人物卡 H1 里第一个中文名段：「Aaron · 亚伦 · 人类圣骑士学徒」→ 亚伦。workflow.json `names` 可覆盖。"""
    card = card_dir(drama, asset_key)
    override = settings(drama).get("names", {}).get(card.name.split("_", 1)[0])
    if override:
        return override
    md = card / ("%s.md" % card.name)
    h1 = next((ln[2:] for ln in md.read_text(encoding="utf-8").splitlines() if ln.startswith("# ")), card.name)
    return next((part.strip() for part in h1.split("·") if re.search(r"[一-鿿]", part)), card.name)


def card_number(asset_key: str) -> str:
    """`c1-1` → `c1`。"""
    m = KEY_RE.match(asset_key)
    if not m:
        raise ShotError("出场人物键 %s 不是 c1 / c1-1 / m7 这样的资产键" % asset_key)
    return "%s%s" % (m.group(1), m.group(2))


def figure_colors(drama: Path, keys: list[str]) -> dict[str, str]:
    """人物卡号（c1）→ 颜色名。登记过的用登记色；没登记的按出现顺序取 FALLBACK 里同镜没用过的色。"""
    table = settings(drama).get("figure_colors", {})
    out: dict[str, str] = {}
    for k in keys:
        n = card_number(k)
        if n in table:
            if table[n] not in FIGURE_RGB:
                raise ShotError("workflow.json figure_colors 的 %s＝%s 不在可用颜色 %s" % (n, table[n], "、".join(FIGURE_RGB)))
            out[n] = table[n]
    # 没登记的按卡号从小到大取色，不按出现顺序：编译器按出场名单、俯视图按走位文件的顺序传进来，
    # 按出现顺序会让同一镜 prompt 说 Riley 是蓝点、图上她却是黄点（chuanyue_yiri follow-up 067，EP1 s6 审查 I38）
    for k in sorted(keys, key=lambda k: (int(re.sub(r"\D", "", card_number(k)) or 0), card_number(k))):
        n = card_number(k)
        if n not in out:
            out[n] = next((c for c in FALLBACK if c not in out.values()), "灰")
    clash = sorted({c for c in out.values() if list(out.values()).count(c) > 1})
    if clash:     # 登记表里允许从不同框的人共用一色；同框撞色读不出谁是谁
        raise ShotError("同一镜里 %s 用了同一个人偶颜色 %s——在 workflow.json figure_colors 里给其中一人换色"
                        % ("、".join(n for n, c in out.items() if c in clash), "、".join(clash)))
    return out


def background_dir(drama: Path, bg: str) -> Path:
    for p in sorted((drama / SETTINGS / "background").rglob(bg + "_*")):
        if p.is_dir() and (p / (p.name + ".md")).is_file():
            return p
    raise ShotError("环境资产 %s 在 2_世界观人设/background 下找不到" % bg)


def background_image(drama: Path, bg: str) -> Path:
    d = background_dir(drama, bg)
    p = d / (d.name + ".png")
    if not p.is_file():
        raise ShotError("环境资产 %s 没有场景图 %s" % (bg, p.name))
    return p
