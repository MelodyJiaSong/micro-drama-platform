# -*- coding: utf-8 -*-
"""场景物件：平面图编号块 → 物件卡 → 真实照片参考 → 正 / 侧 / 背三视图 → Rodin GLB（follow-up 007 / 013）。

一个物件 ＝ 本剧 props/ 下一个目录 `props/p{N}_{名}/`（2026-09-25 起各区 `_assets/` 并入 props，编号见 `tools/props_lib.py`）：
    {key}_{名}.md       资产卡：三个 ```text 块，首行路由键 {key}-1_正面 / {key}-2_侧面 / {key}-3_背面
    asset.toml          [asset] key / name_zh / size_m=[东西, 南北, 高] / queries=[英文检索词] / prompt_en / yaw_deg
                        可选 no_text = true（禁字物件：不抓、不挂照片）· views = ["正面", …]（出哪几面，缺省三面；缺面的不出模）
    ref/                真实世界照片（Wikimedia Commons，许可干净）+ refs.md 逐张记作者与许可
    {key}-1_正面.png …  三视图
    mesh/{key}.glb      Rodin 原始网格（build_scene.py 的 `asset` kind 读它）
    gen_log.json        逐项出图记录与 Rodin 费用，集中后由所属 props / equipment 下的 _internal/archive.jsonl 读写
块在 blocks.toml 里写 `kind = "asset"` + `asset = "p{N}"`（或 `parts`）引用它；**同一件东西全剧只出一份**（rule 4i ①）。
一个物件 ＝ 一个 GLB ＝ 一个物体（2026-09-25）；剧情物件（p1–p14）的卡与 asset.toml 由 `tools/gen_props_szzl.py` 生成，同样走本工具出侧 / 背。

**参考图只用真实照片**：权利人的官方图与游戏截图绝不进生成模型（divergence #8 / #108）。

用法（仓库根目录；参数可以是 prop 目录 / props 根，或 bg / 区 / scenes 目录——后者 ＝ 这些场景的 blocks.toml 引用到的 prop）：
    python tools/gen_bg_assets.py check  <目录…>        # 卡 / toml 契约，不花钱
    python tools/gen_bg_assets.py plan   <目录…>        # 每面的送审稿字数、参考图、负面词末行，不花钱
    python tools/gen_bg_assets.py refs   <目录…>        # 抓真实照片
    python tools/gen_bg_assets.py images <目录…> [--engine auto|codex|elevenlabs]
    python tools/gen_bg_assets.py mesh   <目录…> [--tier Gen-2.5-Medium|Sketch|Regular]
    python tools/gen_bg_assets.py all    <目录…>
    python tools/gen_bg_assets.py all    <目录…> --shard 0/4   # 四个进程各跑一份，不重复提交
每一步只补缺的产物（已存在即跳过，`--force` 覆盖），可中断可续跑。
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from tools import hyper3d_fetch as rodin  # noqa: E402
from tools import codex_image as ci  # noqa: E402
from tools import image_engine as ie  # noqa: E402
from tools import image_fetch as el  # noqa: E402
from tools import check_world_scenes_szzl as gate  # noqa: E402
from tools import props_lib  # noqa: E402
from tools.internal_archive import InternalArchive
from tools.service_request import RequestLog

VIEWS = ("1_正面", "2_侧面", "3_背面")
VIEW_NAMES = tuple(v.split("_", 1)[1] for v in VIEWS)   # asset.toml `views` 的取值
NO_TEXT = "no_text"    # 布尔：物件上不许有可读文字 → refs 不抓照片、正面不挂照片（照片常带字；shengji lessons L14）
VIEWS_KEY = "views"    # 出哪几面：VIEW_NAMES 里取、必含正面，缺省三面；缺面的只当镜头参考、不出模（lessons L15）
# asset.toml [asset] 允许的键，多出来的报错（拼错的键不许静默失效）。brief / from 是给写卡人与溯源看的说明，不驱动产物
FIELDS = ("key", "name_zh", "size_m", "queries", "prompt_en", "yaw_deg", "single", NO_TEXT, VIEWS_KEY, "brief", "from")
NEG_BLOCK = re.compile(r"^## 负面词\s*\n+```text\n(.*?)\n```", re.S | re.M)
UA = "micro-drama-platform/1.0 (asset refs; contact: repo owner)"
LICENSE_OK = re.compile(r"^(cc0|public domain|pd|cc[ -]by(-sa)?[ -]?[0-9.]*)", re.I)
N_REFS = 3
MULTI = re.compile(r"与|和|及|、|群$|杂物|木箱木桶")   # 资产名读起来是几样东西（并列 / 「…群」/ 混杂的一堆）
MIN_BALANCE = 10.0    # Rodin 保底：低于它不再出模（实测 0.5 credit / 件，10 credits ≈ 20 件重出的余量）


def neg_line(block: str) -> str:
    """卡里的负面词块放在送审稿末行
    （gen_bg_images / gen_char_images 共用本函数）。"""
    return "负面词: " + re.sub(r"\s*\n\s*", "", block).strip()


class Asset:
    def __init__(self, d: Path) -> None:
        self.dir = d
        with open(d / "asset.toml", "rb") as f:
            self.spec = tomllib.load(f)["asset"]
        self.key = self.spec["key"]
        self.card = d / f"{d.name}.md"
        self.log_p = d / "gen_log.json"

    def view(self, i: int) -> Path:
        return self.dir / f"{self.key}-{VIEWS[i]}.png"

    @property
    def glb(self) -> Path:
        return self.dir / "mesh" / f"{self.key}.glb"

    def refs(self) -> list[Path]:
        return sorted(p for p in (self.dir / "ref").glob("r*.*") if p.suffix.lower() in (".jpg", ".jpeg", ".png"))

    def prompts(self) -> list[str]:
        """三个 ```text 块的正文（去掉首行路由键），按 -1 / -2 / -3 排。"""
        blocks = re.findall(r"```text\n(.*?)\n```", self.card.read_text(encoding="utf-8"), re.S)
        got = {}
        for b in blocks:
            first = b.split("\n")[0].strip()
            for i, v in enumerate(VIEWS):
                if first == f"{self.key}-{v}":
                    got[i] = "\n".join(b.split("\n")[1:]).strip()
        return [got.get(i, "") for i in range(3)]

    @property
    def no_text(self) -> bool:
        return self.spec.get(NO_TEXT, False)

    @property
    def views(self) -> list[int]:
        """要出的面（VIEWS 下标）；取值由 check() 校验。"""
        return sorted(VIEW_NAMES.index(v) for v in self.spec.get(VIEWS_KEY, VIEW_NAMES))

    def neg(self) -> str:
        m = NEG_BLOCK.search(self.card.read_text(encoding="utf-8"))
        return neg_line(m.group(1)) if m else ""

    def send(self, i: int) -> str:
        """第 i 面的送审稿 ＝ prompt 块 + 卡里「## 负面词」块拼成的末行（场景物件卡没有这一块，负向写在正文里）。"""
        n = self.neg()
        return self.prompts()[i] + ("\n" + n if n else "")

    def log(self, **kw) -> None:
        owner = next((p for p in self.log_p.parents if p.name in {"props", "equipment"}), None)
        InternalArchive.update_json(self.log_p, kw, owner=owner)


def used_keys(scope: Path) -> set[str]:
    """scope 下所有 blocks.toml 里 `asset` 与 `parts` 引用到的 prop 键。"""
    keys: set[str] = set()
    for t in scope.rglob("planning/blocks.toml"):
        for b in tomllib.loads(t.read_text(encoding="utf-8")).get("block", []):
            keys |= {p["asset"] for p in b.get("parts", [])} | ({b["asset"]} if b.get("asset") else set())
    return keys


def find_assets(paths: list[str]) -> list[Asset]:
    out: dict[Path, Asset] = {}
    for p in paths:
        root = Path(p).resolve()
        if root.name == "props":
            dirs = props_lib.scene_objects(root)
        elif root.parent.name == "props" and not props_lib.DIR.match(root.name):       # 分组目录 props/{分组}/
            dirs = [d for d in props_lib.scene_objects(root) if d.parent == root]
        elif props_lib.DIR.match(root.name) and props_lib.in_props(root):
            dirs = [root] if (root / "asset.toml").is_file() else []
        else:
            dirs = [d for d in (props_lib.find(root, k) for k in sorted(used_keys(root))) if d and (d / "asset.toml").is_file()]
        out.update({d: Asset(d) for d in dirs})
    return sorted(out.values(), key=lambda a: int(props_lib.KEY.match(a.key).group(1)))


# ── check ─────────────────────────────────────────────────────────────
def check(a: Asset) -> list[str]:
    errs = []
    for k in ("key", "name_zh", "size_m", "queries", "prompt_en"):
        if k not in a.spec:
            errs.append(f"asset.toml 缺 {k}")
    extra = sorted(set(a.spec) - set(FIELDS))
    if extra:
        errs.append(f"asset.toml 有未登记的键 {extra}——拼错了，或新键没登记进 gen_bg_assets.FIELDS 并被代码读取")
    if not isinstance(a.spec.get(NO_TEXT, False), bool):
        errs.append(f"{NO_TEXT} 只能是 true / false")
    vs = a.spec.get(VIEWS_KEY, list(VIEW_NAMES))
    if not (isinstance(vs, list) and all(isinstance(v, str) for v in vs) and len(set(vs)) == len(vs)
            and set(vs) <= set(VIEW_NAMES) and VIEW_NAMES[0] in vs):
        return errs + [f"{VIEWS_KEY} = {vs!r}：取 {list(VIEW_NAMES)} 里不重复的几面，且必须含{VIEW_NAMES[0]}（侧 / 背挂正面图作参考）"]
    if not a.dir.name.startswith(a.key + "_"):
        errs.append(f"目录名 {a.dir.name} 不以键 {a.key}_ 开头")
    if not props_lib.KEY.match(a.key) or not props_lib.in_props(a.dir):
        errs.append(f"键 {a.key} 不是 p{{N}}，或目录不在 props/ 下——物件只住 props，编号从 props_lib.allocate() 领")
    if MULTI.search(a.spec.get("name_zh", "")) and not a.spec.get("single"):
        # 一个 GLB 只装一个物体（2026-09-25 用户定调）：名字里并列了几样东西，就拆成几件资产，
        # 在 plan 里用 parts 让 build_scene 摆在一起。确实是一件东西的（树屋连着它的环干平台）写 single = "理由"。
        errs.append(f"「{a.spec['name_zh']}」读起来是几样东西——拆成单物体资产、在 plan 里用 parts 组合；"
                    f"确是一件就在 asset.toml 写 single = \"理由\"")
    if not a.card.is_file():
        return errs + [f"没有资产卡 {a.card.name}"]
    yw = gate.yellow_words()
    prompts = a.prompts()
    for i in a.views:
        p = prompts[i]
        if not p:
            errs.append(f"缺 {a.key}-{VIEWS[i]} 的 ```text 块（首行必须是路由键）")
            continue
        hit = [w for w in yw if w in p]
        if hit:
            errs.append(f"{VIEWS[i]} prompt 含黄级专名：{'、'.join(hit[:5])}")
        for tok in gate.IP_RED:
            if tok in p:
                errs.append(f"{VIEWS[i]} prompt 含红级 IP 词：{tok}")
    stale = [a.view(i).name for i in range(len(VIEWS)) if i not in a.views and a.view(i).is_file()]
    if stale:
        errs.append(f"{VIEWS_KEY} 不出这几面，盘上却还有 {stale}——删掉")
    return errs


# ── refs：Wikimedia Commons 真实照片 ────────────────────────────────────
def _get(url: str) -> bytes:
    """Wikimedia 限流严格（实测四进程并发 → 一批 429）：429 按 Retry-After 退避，其余网络错短退避。"""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                time.sleep(1.0)                      # 串行节流：每次请求之间至少 1 秒
                return r.read()
        except urllib.error.HTTPError as e:
            if i == 5:
                raise
            wait = float(e.headers.get("Retry-After") or 0) if e.code == 429 else 0
            time.sleep(max(wait, 15.0 * (i + 1)) if e.code == 429 else 4 * (i + 1))
        except Exception:
            if i == 5:
                raise
            time.sleep(5 * (i + 1))
    return b""


def commons_search(q: str, limit: int = 12) -> list[dict]:
    qs = urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
        "gsrsearch": f"{q} filetype:bitmap", "gsrlimit": limit, "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1280})
    data = json.loads(_get(f"https://commons.wikimedia.org/w/api.php?{qs}"))
    out = []
    for page in sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = (page.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if ii.get("mime") not in ("image/jpeg", "image/png") or ii.get("width", 0) < 800:
            continue
        if not LICENSE_OK.match(lic.strip()):
            continue
        artist = html.unescape(re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", ""))).strip()
        out.append({"title": page["title"], "url": ii.get("thumburl") or ii["url"],
                    "page": ii.get("descriptionurl", ""), "license": lic, "artist": artist[:80]})
    return out


def do_refs(a: Asset, force: bool) -> None:
    if a.no_text:
        print(f"  · {a.key} {NO_TEXT}：不抓照片（照片常带字，会被画进禁字物件）")
        return
    if a.refs() and not force:
        print(f"  · {a.key} refs 已有 {len(a.refs())} 张，跳过")
        return
    (a.dir / "ref").mkdir(exist_ok=True)
    picked, seen = [], set()
    for q in a.spec["queries"]:
        for hit in commons_search(q):
            if hit["title"] in seen:
                continue
            seen.add(hit["title"])
            picked.append(dict(hit, query=q))
            break                              # 每个检索词先拿最相关的一张，保证多样
        if len(picked) >= N_REFS:
            break
    for q in a.spec["queries"]:                # 检索词不够三个时，用第一个词补
        if len(picked) >= N_REFS:
            break
        for hit in commons_search(q):
            if hit["title"] not in seen and len(picked) < N_REFS:
                seen.add(hit["title"])
                picked.append(dict(hit, query=q))
    rows = ["# 参考照片 · " + a.spec["name_zh"], "",
            "> **只收真实世界照片（Wikimedia Commons，许可见下表）**；游戏截图与权利人官方图不进生成模型（divergence #8 / #108）。",
            "", "| 文件 | 检索词 | 标题 | 作者 | 许可 | 出处 |", "|---|---|---|---|---|---|"]
    for i, h in enumerate(picked, 1):
        ext = ".png" if h["url"].lower().endswith(".png") else ".jpg"
        dest = a.dir / "ref" / f"r{i}{ext}"
        dest.write_bytes(_get(h["url"]))
        rows.append(f"| `{dest.name}` | {h['query']} | {h['title'].replace('|', '/')} | "
                    f"{h['artist'].replace('|', '/')} | {h['license']} | {h['page']} |")
    (a.dir / "ref" / "refs.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"  ✓ {a.key} refs {len(picked)} 张")


# ── images ──────────────────────────────────────────────────────────
def _codex(a: Asset, i: int, prompt: str, refs: list[Path]) -> bool:
    tag = ci.render(prompt, refs, a.view(i), "1:1")
    a.log(**{f"codex_{VIEWS[i]}": tag})
    return True


def _elevenlabs(a: Asset, i: int, prompt: str, refs: list[Path]) -> bool:
    key = el.api_key()
    gid = el.create(key, prompt, model=el.DEFAULT_MODEL, quality="medium", aspect="1:1",
                    resolution="2K", refs=[el.inline(p) for p in refs] or None, target=a.view(i))
    el.wait_download(key, gid, a.view(i))
    a.log(**{f"elevenlabs_{VIEWS[i]}": gid})
    return True


def request(a: Asset, i: int) -> tuple[str, list[Path]]:
    """计划和提交使用同一份完整提示。正面参考照片，侧背沿用正面。"""
    refs = ([] if a.no_text else a.refs()[:N_REFS]) if i == 0 else [a.view(0)]
    return a.send(i), refs


def do_plan(a: Asset, engine: str) -> None:
    selected = ie.resolve(engine)
    print(f"■ {a.key} {a.spec['name_zh']} · {selected} · 出{'/'.join(VIEW_NAMES[i] for i in a.views)}"
          f"{' · ' + NO_TEXT if a.no_text else ''}")
    for i in a.views:
        text, refs = request(a, i)
        tail = text.rsplit("\n", 1)[-1]
        neg = (f"末行 {len(tail)} 字：{tail[:12]}…{tail[-36:]}" if text != a.prompts()[i]
               else "卡里没有「## 负面词」块")
        print(f"  {VIEWS[i]} 送审 {len(text)} 字 · 参考 {[r.name for r in refs] or '无'}"
              f"{' · 已出图' if a.view(i).is_file() else ''}\n    {neg}")


def do_images(a: Asset, engine: str, force: bool) -> None:
    selected = ie.resolve(engine)
    generate = _codex if selected == ie.CODEX else _elevenlabs
    for i in a.views:
        out = a.view(i)
        if out.is_file() and not force:
            continue
        if i and not a.view(0).is_file():
            raise RuntimeError(f"{a.key} 缺正面图，无法生成侧面和背面")
        t0 = time.time()
        prompt, refs = request(a, i)
        if not generate(a, i, prompt, refs):
            raise RuntimeError(f"{a.key}-{VIEWS[i]} {selected} 未取得结果")
        print(f"  ✓ {out.name}  {time.time() - t0:.0f}s")


# ── mesh：三视图 → Rodin GLB ───────────────────────────────────────────
def balance(key: str, *, target: Path) -> float | None:
    try:
        req = urllib.request.Request(f"{rodin.API}/check_balance", headers={"Authorization": f"Bearer {key}"})
        data, _, _ = RequestLog(target).http("hyper3d", req, timeout=30)
        return float(json.loads(data)["balance"])
    except Exception:   # noqa: BLE001 —— 余额只做记账，查不到不影响出模
        return None


def do_mesh(a: Asset, tier: str, force: bool) -> None:
    if len(a.views) < len(VIEWS):
        print(f"  · {a.key} 只出{'/'.join(VIEW_NAMES[i] for i in a.views)}（{VIEWS_KEY}）：只当镜头参考，不出模")
        return
    if a.glb.is_file() and not force:
        return
    views = [a.view(i) for i in range(3)]
    if not all(v.is_file() for v in views):
        print(f"  ! {a.key} 三视图不齐，不出模")
        return
    key = rodin.api_key()
    b0 = balance(key, target=a.glb)
    if b0 is not None and b0 < MIN_BALANCE:
        raise RuntimeError(f"Rodin 余额 {b0} < 保底 {MIN_BALANCE}（留给第一季重出模），本件不出模——充值后重跑 mesh 即补")
    t0 = time.time()
    job = rodin.create_job(key, a.spec["prompt_en"], views, list(a.spec["size_m"]), tier, "Raw", target=a.glb)
    rodin.wait(key, job["jobs"]["subscription_key"], 600, target=a.glb)   # 10 分钟不出就跳过（超时 raise，外层记账后继续）
    rodin.download(key, job["uuid"], a.glb)
    b1 = balance(key, target=a.glb)
    a.log(rodin_uuid=job["uuid"], rodin_tier=tier, rodin_cost=(b0 - b1) if b0 is not None and b1 is not None else None,
          rodin_balance_after=b1)
    print(f"  ✓ {a.glb.name}  {a.glb.stat().st_size // 1024} KB  {time.time() - t0:.0f}s  credits {b0}→{b1}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("check", "plan", "refs", "images", "mesh", "all"))
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--engine", default=ie.AUTO, choices=ie.CHOICES,
                    help="auto ＝ 只用 Codex（follow-up 341；ElevenLabs 须用户允许；图片不用即梦）；显式指定 ＝ 只用那一家")
    ap.add_argument("--tier", default="Gen-2.5-Medium", choices=("Gen-2.5-Medium", "Sketch", "Regular"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--shard", default="0/1", help="k/n：只做第 k 份（共 n 份），多进程并发时各拿不相交的一份")
    args = ap.parse_args()
    assets = find_assets(args.paths)
    k, n = (int(x) for x in args.shard.split("/"))
    if not 0 <= k < n:
        raise SystemExit(f"--shard {k}/{n}：k 从 0 数到 n-1（{k}/{n} 会漏掉第 0 份）")
    assets = assets[k::n]
    if not assets:
        raise SystemExit("范围里没有任何场景物件（props/p{N}_*/asset.toml）")
    bad = 0
    for a in assets:
        errs = check(a)
        if errs:
            bad += 1
            print(f"❌ {a.dir.relative_to(REPO)}")
            for e in errs:
                print(f"   - {e}")
    print(f"资产 {len(assets)} 个 · 契约不过 {bad}")
    if args.step == "check" or bad:
        return 1 if bad else 0
    if args.step == "plan":
        for a in assets:
            do_plan(a, args.engine)
        return 0
    # 一件资产卡住（服务超时或网络断开）就记下来跳过，接着做下一件——
    # 用户 2026-09-24：「哪一步太久没反应就跳过，继续做剩下的」。产物按文件落盘，下次重跑只补缺的。
    skipped: list[str] = []
    for a in assets:
        print(f"■ {a.key} {a.spec['name_zh']}", flush=True)
        for step, fn in (("refs", lambda: do_refs(a, args.force)),
                         ("images", lambda: do_images(a, args.engine, args.force)),
                         ("mesh", lambda: do_mesh(a, args.tier, args.force))):
            if args.step not in (step, "all"):
                continue
            try:
                fn()
            except (Exception, SystemExit) as e:   # noqa: BLE001
                msg = f"{a.key} {step}：{str(e)[:200]}"
                a.log(**{f"skipped_{step}": str(e)[:300]})
                if step == "refs":
                    # 找不到参考照片不该拖住整件资产：退成纯文字出图，日志里记下来，之后可以 --force 补照片重出
                    print(f"  ⚠ {msg} —— 无参考照片，改纯文字出图", flush=True)
                    continue
                print(f"  ⏭ 跳过 {msg}", flush=True)
                skipped.append(msg)
                break
    print(f"\n完成 {len(assets) - len(skipped)} / {len(assets)}；跳过 {len(skipped)}")
    for s in skipped:
        print(f"  ⏭ {s}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
