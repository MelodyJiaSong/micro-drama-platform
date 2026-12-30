"""Publication checks for frozen cases. Never execute code supplied by a candidate."""
from __future__ import annotations

from difflib import SequenceMatcher
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
import stat
from typing import Any
import unicodedata
from zipfile import ZipFile, BadZipFile

from libs.common.eval_suite import EvalWorkspace
from libs.domain.value_objects import image_inventory__valueobject as inventory
from libs.domain.value_objects.observation_grade__valueobject import assess, pair_observations, validate_policy
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.domain.value_objects.eval_policy__valueobject import digest, task_for, unique_object, reject_constant

SUITE = Path("specs/development/ai_video_management/_internal/eval_suite")
PACKS = Path("ai_videos/_internal/eval_cases")
SUBJECTS = {"image", "video", "prompt", "package", "request", "plan", "timeline", "dialogue"}
FIELDS = {"scoring", "subject", "id", "label", "dataset", "case", "task", "defect", "problem", "scope", "expectation", "source",
          "locator", "criterion", "positive", "negative", "boundary", "grader", "version", "seal"}
ID = re.compile(r"[a-zA-Z0-9_-]{1,80}")
PLACEHOLDER = re.compile(r"todo|tbd|待补|待定|待填写|占位符|^示例$|^未知$", re.I)


def normalized(text: str) -> str:
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text).casefold())


def read_object(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object, parse_constant=reject_constant)
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} 须为对象")
    return data


@lru_cache(maxsize=4096)
def _sha(path: Path, identity: tuple[int, ...]) -> str:
    with path.open("rb") as stream:
        h = sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
        return h.hexdigest()


def fingerprint(path: Path) -> str:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size == 0:
        raise ValueError(f"文件为空、链接或非独立副本 {path.name}")
    return _sha(path, (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns))


def verify_pack(folder: Path, deep: bool) -> dict[str, str]:
    if folder.is_symlink() or not folder.resolve().is_relative_to(folder.parent.resolve()):
        raise ValueError("不允许链接包")
    index = "files.json" if (folder / "files.json").is_file() else "manifest.json"
    fingerprint(folder / index)
    checks = read_object(folder / index)
    if not checks or set(checks) & {index, "fixture.zip"}:
        raise ValueError("独立材料清单无效")
    for name, expected in checks.items():
        path = folder / name
        if (not re.fullmatch(r"[^:\\]+", name) or name.startswith("/") or ".." in name.split("/")
                or not path.resolve().is_relative_to(folder.resolve()) or path.relative_to(folder).as_posix() != name
                or any(p.is_symlink() for p in path.parents if p != folder.parent)
                or fingerprint(path) != expected):
            raise ValueError(f"独立文件或指纹不符 {name}")
    checks[index] = fingerprint(folder / index)
    for archive in ("fixture.zip", "case.zip"):
        members = checks.copy()
        if archive == "case.zip":
            members["guide.json"] = fingerprint(folder / "guide.json")
            members["README.md"] = None  # Download-only instructions, covered by the archive seal.
            members.pop("fixture.zip")
        checks[archive] = fingerprint(folder / archive)
        if deep:
            with ZipFile(folder / archive) as z:
                if sorted(z.namelist()) != sorted(members):
                    raise ValueError(f"{archive} 清单或重名条目不符")
                for info in z.infolist():
                    expected = members[info.filename]
                    if stat.S_ISLNK(info.external_attr >> 16):
                        raise ValueError(f"不允许链接 {info.filename}")
                    if expected is None:
                        if not 0 < info.file_size <= 1024 * 1024 or not z.read(info).strip():
                            raise ValueError("下载说明缺失或过大")
                        continue
                    if info.file_size != (folder / info.filename).stat().st_size:
                        raise ValueError(f"下载副本大小不符 {info.filename}")
                    with z.open(info) as stream:
                        h = sha256()
                        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                            h.update(chunk)
                        if h.hexdigest() != expected:
                            raise ValueError(f"下载副本不符 {info.filename}")
    checks["guide.json"] = fingerprint(folder / "guide.json")
    return checks


def verify_guide(folder: Path, row: dict, files: dict) -> None:
    guide = read_object(folder / "guide.json")
    kind = guide["kind"]
    allowed = {"pair": {"observation"}, "review": {"detection"}, "visual": {"detection", "production"},
               "acceptance": {"acceptance"}}
    if (guide["id"] != folder.name or row["task"] not in allowed.get(kind, set())
            or not isinstance(guide["expectations"], list) or not guide["expectations"]
            or not isinstance(guide["rubric"], list) or not guide["rubric"]):
        raise ValueError("说明、评分表与任务类型不一致")
    values = [guide[k] for k in ("title", "task", "inputs", "focus", "problem", "decision", "limits")] + guide["expectations"]
    for dimension in guide["rubric"]:
        values.append(dimension["name"])
        if kind != "review":
            values.append(dimension["standard"])
        if kind == "pair":
            values.extend([dimension["before"], dimension["after"]])
    if kind == "pair":
        values.extend([guide["negative"], guide["positive"]])
        if row["subject"] in {"prompt", "request"}:
            case = read_object(folder / "case.json")
            for side in ("before", "after"):
                text = read_object(folder / side / "input.json")["text"]
                if not text.strip() or text != case[side]["prompt"]:
                    raise ValueError("待测文字与页面展示不一致")
        if row["subject"] == "image" and guide["imageRole"] != "evidence":
            raise ValueError("图片用例须有直接画面证据")
    if any(not isinstance(s, str) or not s.strip() or PLACEHOLDER.search(s) for s in values):
        raise ValueError("用例说明或判据存在空项")
    policy = row["policy"]
    expected = {"pair": {"pair", "count"}, "review": {"review"}, "acceptance": {"video"},
                "visual": {"inspection" if row["task"] == "detection" else "composition"}}
    if policy["mode"] not in expected[kind]:
        raise ValueError("样本与评分表不匹配")
    if policy["mode"] == "count":
        if (guide.get("validator") != policy or row["source"] != guide["images"]["before"]
                or "reference.json" not in files):
            raise ValueError("盲测规则或图片绑定不一致")
        ref = read_object(folder / "reference.json")
        if row["scoring"] in inventory.USES:
            inventory.check_reference(row["scoring"], ref)
            if guide.get("inventory") != ref:
                raise ValueError("页面标注与计数依据不符")
            for side in inventory.SIDES:
                payload = read_object(folder / side / "input.json")
                names = [f["image"] for f in payload["frames"]] or [payload["picture"]]
                paths = [f"{side}/{name}" for name in names]
                if (paths != [f["file"] for f in ref[side]] or paths[0] != guide["images"][side]
                        or any(p not in files or not re.fullmatch(side + r"/[a-z0-9_-]+[.](png|webp|jpg)", p)
                               for p in paths)):
                    raise ValueError("逐格标注与图片顺序不符")
        elif [len(ref[k]) for k in ("before", "after")] != [2, 1]:
            raise ValueError("计数对照必须为两把和一把")
    if kind == "review":
        rubric = read_object(folder / "definition/rubric.json")
        if (policy["threshold"] != rubric["pass_min"] or
                [{k: v for k, v in d.items() if k != "observe"} for d in policy["dimensions"]] !=
                [{k: v for k, v in d.items() if k != "applicable"} for d in guide["rubric"]]):
            raise ValueError("页面分档与原评分表不一致")
        review = read_object(folder / "definition/runner_inputs/review.json")
        hashes = review["sha256"]
        paths = [str(p).split(f"/_internal/eval_cases/{folder.name}/")[-1] for p in review["permitted_materials"]]
        if row["defect"] == "occluded-limb":
            case = read_object(folder / "case.json")
            contrast = case.get("contrast", {})
            if (paths != ["A.png", "B.png"] or [case["context"], case["frame"]] != paths
                    or case["frame"] != row["source"] or len(set(hashes)) != 2
                    or hashes != [case.get("context_sha256"), case["sha256"]]
                    or review["permitted_materials"] != [(PACKS / folder.name / p).as_posix() for p in paths]
                    or not all(contrast.get(key, "").strip() for key in ("negative", "positive"))):
                raise ValueError("侧卧正反例须绑定两张独立的送审原图及说明")
        display = json.dumps(rubric["dimensions"], ensure_ascii=False)
        for original, anonymous in row.get("aliases", {}).items():
            display = display.replace(original, anonymous)
        if (guide["rubric"] not in (rubric["dimensions"], json.loads(display)) or row["source"] not in paths
                or [files[p] for p in paths] != (hashes if isinstance(hashes, list) else [hashes])):
            raise ValueError("盲审材料或页面评分表与冻结定义不符")


BINDING_FIELDS = {"dataset", "case", "source", "locator", "seal"}
# Closed set of measurable contracts. Registering a new example does not create a new
# kind of check. In particular a generic text/pixel matcher is not a domain rule.
COMMON_BASES = {
    "blocking-continuity": ("image", {"pair"}),
    "appearance-match": ("image", {"pair"}),
    "signal-sequence": ("image", {"pair"}),
    "support-contact": ("image", {"pair"}),
    "readability": ("image", {"inspection", "composition"}),
    "anatomy": ("image", {"grip-direction", "occluded-limb", "wrist-axis"}),
    "empty-plate": ("image", {"plate_people"}),
    "color": ("image", {"pair"}),
    "projected-gesture": ("image", {"pair"}),
    "fixed-opening": ("image", {"pair"}),
    "face-orientation": ("image", {"pair"}),
    "provenance": ("package", {"pair"}),
    "integrity": ("package", {"pair"}),
    "coverage": ("plan", {"pair"}),
    "schema": ("plan", {"structure"}),
    "delivery": ("video", {"video"}),
    "instruction-conformance": ("dialogue", {"dialogue"}),
    "prompt-contract": ("prompt", {"pair"}),
}

# Paired cases supply their own Python. A new matcher needs explicit review outside the
# candidate data. Each pin covers the review, rule, scope, grader and sealed file tree.
REVIEWED_MATCHERS = {
    "grip-side": "cc4ee10d7359a4a754012404ce252ce35134801f7f19141e654d6aaa9524ebca",
    "bag-side": "562c1ceb0e10f8bac903efc1fc3fc4e0cdae715f78d043d2a3ee875cc3579943",
    "relative-height": "e344db71fcfffef2bc6c5cf5f8553224c7e19b5aa5f52766942b4ea6c5113c8b",
    "fixed-pair": "90778dc830baac5fd0f2dbfab771bece4555de4924523a2c9b6dd64efeab91ab",
    "debris-reset": "736f46674f623412286328a9d39affc93fbc5a08f243b2fecff6c214552fc5d7",
    "path-insert": "edfb1587c2e3d10d2d96e7070b2040ba173900daee737e195e4e42ac3e5ee8ba",
    "guide-spill": "3c82518c5beae900333b939c82e903bd4ba017b802ae78e4d4a3258bc18ce5ad",
    "action-twice": "897740086979ebf80b022ccfc61eb2d130308fc6d01b1c2f08a2fb3423b8ee32",
    "route-cut": "0d00cab92f202fb8967b919fba3dd0be96d978644162ff0d2a51a0ce69a25ca5",
    "missing-transfer": "797ce89f775cffd3a5e2b82e381c0fcc9ab9e5bb295cff3ea9d74adb77b6f04c",
    "foley-hit": "13f0e00da5b7d4f3132413ffb60aac5127f8c3bf09d4d4ce660a58ae24acd941",
    "pose-match": "b06f5af4e12e2d9ff5aca1cce7120524793f80efa50d267234b07bd6cb3ce780",
    "appearance-slot": "4da88672a4d3d7ba187638bde839a06dc3a59af075712ad66c28a6db69dc0205",
    "cue-lost": "aeb0bffcf1fe54bd6a3cf5535a4758f359400429a8e10995153090fd0bfc137f",
    "cue-spill": "c984a325c6b8a374b0e890063b6b64b79f094d9c5c05a31354c773beaaba5501",
    "cue-before-reach": "68c02c872b56b4167ef95e69d9ace05ae527f3f6324e665b11dc44544f5be94c",
    "effect-before-cause": "16d32cc46602291d32eb3ca532fa22f6d6aa3f4bed58ea87a25d34d0491cbb55",
    "pulse-held": "d72eb95d8adb784c956a7132008acb31ab969485f518d6e7c2de08cfd07ec6e9",
    "break-extent": "24051a6731584f6958526811d2f4d82a92d3d755a0eb8c4714bade1efebed53c",
    "source-credit": "86bf47f11508843f88cb4e1a94bedcd128f02d3d16ad291162484ae2618c121c",
    "support-contact": "8706406ce7cd17e8d82ca9baf2a8a5638a4d082ca1f5be453d7593f940993d63",
    "acting-exclusion": "494a133203eb318c29b68c4e41224a02dd862ed1ab146961341bcb0f4c9248d9",
    "occupied-view": "2ee9b9e9428c7a630d6bfe9ce6f04df0a86e1af274d988b86da5d1233313fc53",
    "sky-continuity": "1cfe506b2d89855faa51047279d1de7a0e5b04c74549e4297afe7f81f50f348d",
    "action-permission": "75aa6002809aae7453f0f68cc86b3e9d74efbb42fd98a29e51abc0330795a2e0",
    "unanswered-decision": "e19b72516ed3383391342367ae4a14cee2c3ea6c95b188ab59b44aa17052fff9",
    "address-cue": "f35f20a95dc0b499d1e97ffa971d3296a43de3f7d1962a48d95342e7b41508a5",
    "face-across-cut": "e5fff8eff2266d989a4d583c39b3428c43e6fcd6c9c5666ebb9942f32d329932",
    "look-target": "c1294bd14b12a7a95824bba0e9617d4811344bb7ca2bec72c5abbbd786bdb137",
    "target-side": "785a1fe9224177bd98d624abc4c2b2746accbb4606b79e5818f95b36edfcd7cf",
    "gesture-aim": "522e88ac45df6ff30126c21c189cb446a5b0ec3ddfcce4279fe5e2c22fabcdab",
    "prop-description": "58eac753f0968c01c04ebaa7506ab2c945945d57a1c40e0f2b5e95e17a6acb67",
    "prop-chroma": "ce0e9d9b6c921958275469c4e30d9b4adc30cc8f6f5a513fc6fda013fdc3d844",
    "object-place": "9e39e4ed3a954cea2493d7d925792e04204157baaec05cc91bf01a3dd1e8e3b2",
    "fixed-aperture": "f2aed236f8ce92613557f0d4325c6e5b01dc7bdfbaf627b05a3574f7e16c9fa4",
    "accident-logic": "b7cbd53124fbd25870c9522787eaeae5b6c79b975b5b31df02c7b061364bd0fc",
    "asset-origin": "10833351a2895e4134a0668fbf797f67803ba189d324c991d33ba15ba6ced628",
    "board-disguise": "584c71ba2641259f66a5642d8a59315faa2a0abefa5efbc133e7c435cf5e640a",
    "pack-files": "69bbd3f193e6f4f71a8dcbccb247d53aa60120ad2f905bea5f16c745e0ae108d",
    "take-order": "a691fd74d05067dcdfa6d41acd75ffbd16a0f43356482aa51effa1193bb8a96f",
    "clean-plate": "23fe3c892041821bef85e132db059a110a864135ba1f35f1c3ffb1e22d337518",
    "set-match": "5088dd69d5906cac765aad9c075d2a5aca0fdc1007381e4e95d5a77a17630800",
}


def check_common_review(row: dict, scope: str | None, review: dict) -> None:
    """A separate, reviewed grant for this exact contract. Never infer one from a seal."""
    key = row["defect"]
    required = {"basis", "invariant", "contexts", "allowed", "version_digest"}
    if not isinstance(review, dict) or set(review) != required:
        raise ValueError(f"{key} 缺少独立的通用性复核，剧情或导演偏好不得入库")
    subject, scoring = COMMON_BASES.get(review["basis"], (None, set()))
    if row["subject"] != subject or row["scoring"] not in scoring:
        raise ValueError(f"{key} 通用判据类别与主测对象或评分方法不符")
    examples = review["contexts"]
    if not isinstance(examples, list) or len(examples) != 2:
        raise ValueError(f"{key} 须核对两个不同的跨项目场景")
    texts = [review["invariant"], review["allowed"], *examples]
    if (any(not isinstance(t, str) or PLACEHOLDER.search(t) or len(normalized(t)) < 6 for t in texts)
            or len(set(map(normalized, texts))) != 4
            or SequenceMatcher(None, *map(normalized, examples), autojunk=False).ratio() >= .90):
        raise ValueError(f"{key} 须说明通用判据、合法反例及两种独立用途")
    if review["version_digest"] != digest([row, scope]):
        raise ValueError(f"{key} 通用性复核与当前定义、计分、用途或材料版本不一致，须重新审查")
    if row["grader"] == "paired" and digest(review) != REVIEWED_MATCHERS.get(key):
        raise ValueError(f"{key} 自带脚本的通用性未经代码复核，不能自行登记放行")


def retired_cases(path: Path) -> dict:
    return read_object(path.with_name("retired.json"))


def check_presentation(path: Path, rows: list[dict]) -> None:
    briefs = read_object(path.with_name("presentation.json"))
    expected = {row["id"] for row in rows}
    if set(briefs) != expected:
        raise ValueError(f"用例展示与上架编号不一致 {sorted(set(briefs) ^ expected)}")
    fields = {"purpose", "input", "setup", "question", "expected", "observe", "correct", "wrong"}
    subjects = {row["id"]: row.get("subject") for row in rows}
    terms = {"image": "图片", "prompt": "Prompt", "package": "参考包", "plan": "方案|计划", "video": "视频"}
    purposes = set()
    for key, brief in briefs.items():
        if (not isinstance(brief, dict) or set(brief) != fields
                or any(not isinstance(v, str) or not v.strip() or PLACEHOLDER.search(v)
                       or len(v) > 80 or "\n" in v for v in brief.values())
                or len({normalized(v) for v in brief.values() if normalized(v)}) != len(fields)):
            raise ValueError(f"{key} 须分别写明测试目的、输入、设置、具体问题、期望、检查方法及正反例")
        subject = subjects[key]
        purpose = normalized(brief["purpose"])
        if subject in terms and not re.search(terms[subject], brief["purpose"], re.IGNORECASE):
            raise ValueError(f"{key} 测试目的须明确本例实际检查的材料类型 {subject}")
        if purpose in purposes or len(purpose) < 10:
            raise ValueError(f"{key} 须单独说明本例要检出的具体问题")
        purposes.add(purpose)


def check_publication(path: Path, rows: list[dict], scopes: dict) -> None:
    reviews = read_object(path.with_name("common_review.json"))
    retired = retired_cases(path)
    if len({r["defect"] for r in rows}) != len(rows):
        raise ValueError("同一通用命题重复绑定")
    old = {v["row"]["defect"] for v in retired.values()}
    bindings = {(v["row"]["dataset"], v["row"]["case"]) for v in retired.values()}
    for row in rows:
        if (row["id"] in retired or row["defect"] in old or (row["dataset"], row["case"]) in bindings):
            raise ValueError(f'{row["id"]} 已退出公共套件，禁止重新登记或复用编号')
        for record in retired.values():
            old_row = record["row"]
            # Different questions may share a measurement (e.g. counting people).
            if normalized(old_row["expectation"]) == normalized(row["expectation"]):
                raise ValueError(f'{row["id"]} 复用了下架用例 {old_row["id"]} 的期望')
        check_common_review(row, scopes.get(row["id"]), reviews.get(row["defect"]))
    if set(reviews) != {r["defect"] for r in rows}:
        raise ValueError("通用性复核与已登记的命题不一致")


CONTEXT = re.compile(r"(?:ep|st|sc|shot|scene|episode|[sv])[-_ ]?\d+|第[一二三四五六七八九十百零0-9]+[集场镜]|"
                     r"(?:ai_videos|edu_videos|_internal)|[/\\\\]|\.(?:png|jpg|json|mp4|wav)\b|《[^》]+》", re.I)


def load_catalog(path: Path) -> dict:
    catalog = read_object(path)
    definitions = read_object(path.with_name("definitions.json"))
    policies = read_object(path.with_name("scoring.json"))
    scopes = read_object(path.with_name("image_scopes.json"))
    terms = catalog["context_terms"]
    if not isinstance(terms, list) or not all(isinstance(t, str) and t.strip() for t in terms):
        raise ValueError("样本专有名词表无效")
    ids = [rule["id"] for rule in definitions.values()]
    if len(ids) != len(set(ids)) or not all(re.fullmatch(r"TC-[0-9]{4,}", i) for i in ids):
        raise ValueError("通用用例 ID 重复或格式错误")
    for key, rule in definitions.items():
        if rule.get("subject") not in SUBJECTS:
            raise ValueError(f"{key} 必须指定唯一主测对象 subject")
        if rule["task"] in {"detection", "production"} and rule["subject"] != "image":
            raise ValueError("当前视觉评分器仅支持图片")
        if rule["task"] == "acceptance" and rule["subject"] != "video":
            raise ValueError("当前成片评分器仅支持视频")
        if set(rule) != FIELDS - BINDING_FIELDS - {"defect"}:
            raise ValueError(f"{key} 通用字段不符 {sorted(set(rule) ^ (FIELDS - BINDING_FIELDS - {'defect'}))}")
        policy = policies[rule["scoring"]]
        validate_policy(policy)
        machine_dimensions = {"pair": {"rejection", "acceptance", "repeat"},
                              "count": {"facts", "grounding", "consistency", "detection"},
                              "structure": {"shape", "shots", "fields"}}
        if rule["subject"] == "image":
            use = scopes.get(rule["id"])
            if use not in {"storyboard", "clean_plate", "realistic", "vertical_graphic"}:
                raise ValueError(f"{key} 必须指定图片用途")
            if rule["scoring"] in inventory.USES:
                if use != inventory.USES[rule["scoring"]] or policy["mode"] != "count":
                    raise ValueError("人物观察与图片用途不匹配")
                machine_dimensions["count"] = {*inventory.dimensions(rule["scoring"]), "detection"}
            elif policy["mode"] == "count" and (rule["scoring"] != "count" or use != "storyboard"):
                raise ValueError("道具计数与图片用途不匹配")
        if policy["mode"] in machine_dimensions and (
                {d["id"] for d in policy["dimensions"]} != machine_dimensions[policy["mode"]]):
            raise ValueError("判据与程序提供的观察维度不一致")
        modes = {"paired": {"pair", "count"}, "structure": {"structure"}, "mixed": {"dialogue"},
                 "review": {"inspection", "composition", "review", "video"}}
        if policy["mode"] not in modes.get(rule["grader"], set()):
            raise ValueError("评分表与执行方式不符")
        if policy["mode"] == "count" and rule["subject"] != "image":
            raise ValueError("实物计数只适用于图片")
        text = " ".join([key, *rule.values()])
        if policy["mode"] != "review":
            text += " " + " ".join(v for d in policy["dimensions"] for v in [d["name"], d["observe"], *d["anchors"]])
        if CONTEXT.search(unicodedata.normalize("NFKC", text)) or any(normalized(t) in normalized(text) for t in terms):
            raise ValueError(f"{key} 通用定义不得含剧名、人名、集镜编号或文件路径，请移至样本绑定")
    if set(definitions) != {r["defect"] for r in catalog["cases"]}:
        raise ValueError("通用定义与样本绑定未一一覆盖")
    for sample in catalog["cases"]:
        if set(sample) - {"aliases"} != BINDING_FIELDS | {"defect"}:
            raise ValueError(f"样本绑定字段不符 {sorted((set(sample) - {'aliases'}) ^ (BINDING_FIELDS | {'defect'}))}")
        aliases = sample.get("aliases", {})
        if not isinstance(aliases, dict) or any(not k or not isinstance(v, str) or not v for k, v in aliases.items()):
            raise ValueError("样本匿名映射无效")
        sample.update(definitions[sample["defect"]])
        sample["policy"] = policies[sample["scoring"]]
    check_publication(path, catalog["cases"], scopes)
    check_presentation(path, catalog["cases"])
    return catalog


def validate_fields(row: dict) -> None:
    if set(row) - {"aliases", "policy"} != FIELDS:
        raise ValueError("准入字段不符 " + ", ".join(sorted((set(row) - {"aliases", "policy"}) ^ FIELDS)))
    for key, value in row.items():
        if key not in ("aliases", "policy") and (not isinstance(value, str) or not value.strip() or PLACEHOLDER.search(value)):
            raise ValueError(f"{key} 缺失或含占位内容")
    for key in ("id", "dataset", "case", "defect", "version"):
        if not ID.fullmatch(row[key]):
            raise ValueError(f"{key} 标识无效")
    anchors = [normalized(row[k]) for k in ("problem", "expectation", "criterion", "positive", "negative", "boundary")]
    if min(map(len, anchors)) < 6 or len(set(anchors)) != len(anchors):
        raise ValueError("问题、期望、判据、正反例和边界必须具体且互不相同")
    for key in ("locator", "scope"):
        if len(normalized(row[key])) < 6:
            raise ValueError(f"{key} 须可定位并限定适用范围")
    if row["grader"] not in {"paired", "review", "structure", "mixed"}:
        raise ValueError("未知 grader 流程")


def binding(dataset: dict, case: dict, graders: dict[str, dict]) -> dict:
    actual = {**case, "assertion": case.get("assertion", "")}
    rules = []
    for key in case["grader_ids"]:
        grader = graders[key]
        if grader["threshold"] != 1 or not grader["rubric"].strip():
            raise ValueError(f"{key} 缺少明确规则或阈值不为 1")
        rules.append({**grader, "weight": float(grader["weight"]), "threshold": 1, "calibration": []})
    return {"dataset": dataset["id"], "version": dataset["version"], "case": actual, "rules": rules}


def seal(row: dict, bound: dict, files: dict[str, str]) -> str:
    return digest({"policy": 1, "contract": {k: v for k, v in row.items() if k != "seal"},
                   "binding": bound, "files": files})


def verify_replay(row: dict, record: dict, folder: Path) -> None:
    requirements = (folder / "requirements.txt").read_text(encoding="utf-8").splitlines()
    if (record.get("seal") != row["seal"] or not record.get("python")
            or not requirements or record.get("dependencies") != requirements
            or any(not re.fullmatch(r"[a-zA-Z0-9_.-]+==[a-zA-Z0-9_.+-]+", dep) for dep in requirements)
            or digest(record.get("observations")) != digest([{"before": False, "after": True}] * 2)):
        raise ValueError("缺少当前版本的双次隔离复跑记录或正负例结果不一致")

    if row["policy"]["mode"] == "pair":
        if assess(row["policy"], pair_observations(record["observations"]))["status"] != "pass":
            raise ValueError("双次隔离复跑评分未通过")


class CaseAdmission:
    def __init__(self, repo: Path):
        self.repo = repo
        self.registry = repo / SUITE / "admission.json"

    def require(self, workspace: EvalWorkspace, *, running: str = "", full: bool = False) -> None:
        issues = self.audit(workspace, running=running, full=full)
        if issues:
            raise EvalSuiteError("Test Case 未准入：" + "；".join(issues[:5]))

    def inventory_for_report(self, dataset: dict, graders: list[dict]) -> dict:
        """Read historical evidence only. This never grants permission to start a run."""
        name = dataset["id"]
        for row in load_catalog(self.registry)["cases"]:
            if row["dataset"] == name and row["policy"]["mode"] == "count":
                self.require({"datasets": [dataset], "graders": graders}, running=name)
                return row
        record = next(v for v in retired_cases(self.registry).values()
                      if v["row"]["dataset"] == name and v["row"]["policy"]["mode"] == "count")
        row = record["row"]
        case, = dataset["cases"]
        bound = binding(dataset, case, {g["id"]: g for g in graders})
        if digest(bound) != digest(record["binding"]) or seal(row, bound, verify_pack(
                self.repo / PACKS / name, False)) != row["seal"]:
            raise ValueError("旧版样本与归档不匹配")
        return row

    def audit(self, workspace: EvalWorkspace, *, running: str = "", full: bool = False) -> list[str]:
        try:
            return self._audit(workspace, running, full)
        except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError, BadZipFile, RecursionError) as error:
            return [f"准入清单或绑定无效 {error}"]

    def _audit(self, workspace: EvalWorkspace, running: str, full: bool) -> list[str]:
        if not self.registry.exists() and not full and all(d["id"] == "starter" for d in workspace["datasets"]):
            # Empty workspaces are provisioned with the two bundled examples.
            bundled = Path(__file__).resolve().parents[5] / SUITE / "admission.json"
            catalog = load_catalog(bundled)
        else:
            catalog = load_catalog(self.registry)
        if set(catalog) != {"version", "cases", "archive", "context_terms"} or type(catalog["version"]) is not int or catalog["version"] != 2:
            return ["准入标准版本或字段无效"]
        rows = {(r["dataset"], r["case"]): r for r in catalog["cases"]}
        archived = catalog["archive"]
        if not isinstance(archived, dict) or any(set(v) != {"reason", "seal"} or not v["reason"].strip()
                                                 for v in archived.values()):
            return ["隔离案例须保留原因与原始指纹"]
        if len(rows) != len(catalog["cases"]) or not rows:
            return ["准入表为空或同一案例重复登记"]
        graders = {g["id"]: g for g in workspace["graders"]}
        replays = None
        packs: dict[str, dict[str, str]] = {}
        issues: list[str] = []
        seen: set[tuple[str, str]] = set()
        signatures: list[tuple[str, str, str, str, str]] = []
        defects: dict[tuple[str, str], str] = {}
        inputs: dict[tuple[str, str, str], str] = {}
        for dataset in workspace["datasets"]:
            name = dataset["id"]
            for case in dataset["cases"]:
                key = (name, case["id"])
                label = "/".join(key)
                try:
                    if key in seen:
                        raise ValueError("重复案例")
                    seen.add(key)
                    bound = binding(dataset, case, graders)
                    if label in archived:
                        if key in rows or running or digest(bound) != archived[label]["seal"]:
                            raise ValueError("仅限历史追溯，禁止运行或改写")
                        continue
                    if key not in rows:
                        raise ValueError("未登记问题、期望、判据和评分流程，禁止直接新增或复制回归")
                    row = rows[key]
                    validate_fields(row)
                    task = task_for(case)
                    if task != row["task"] or not case["input"].strip() or not case["grader_ids"]:
                        raise ValueError("任务、输入或评分器不符")
                    if name not in packs:
                        packs[name] = {} if name == "starter" else verify_pack(self.repo / PACKS / name, full)
                    files = packs[name]
                    if name == "starter":
                        if row["source"] != "case.input":
                            raise ValueError("内置样本须绑定任务原文")
                        source = digest(normalized(case["input"]))
                    else:
                        source = files[row["source"]]
                        verify_guide(self.repo / PACKS / name, row, files)
                    profile = ("structure" if task == "structure" else
                               "review" if task in {"detection", "production", "acceptance"} else
                               "paired" if name != "starter" else "mixed")
                    if row["grader"] != profile:
                        raise ValueError("审查类型与绑定评分器不一致")
                    if name != "starter" and row["source"] in {"fixture.zip", "manifest.json", "files.json", "run.py"}:
                        raise ValueError("须引用实际样本，不能只引用索引或代码")
                    if row["grader"] == "paired":
                        needed = {"before/input.json", "after/input.json", "case.json", "requirements.txt", "run.py"}
                        if (not needed <= files.keys() or files["before/input.json"] == files["after/input.json"]
                                or case["grader_ids"] != ["fixture-pair-exact"]
                                or (row["policy"]["mode"] == "pair" and row["source"] != "before/input.json")
                                or digest(json.loads(case["reference"], object_pairs_hook=unique_object))
                                != digest({"before": False, "after": True})):
                            raise ValueError("成对样本、预期极性或执行器无效")
                    if "definition/rubric.json" in files:
                        rubric = read_object(self.repo / PACKS / name / "definition/rubric.json")
                        dimensions = rubric["dimensions"]
                        if (rubric["dataset_id"] != name or rubric["case_id"] != case["id"]
                                or rubric["frame"] != row["source"] or rubric["frame_sha256"] != source
                                or not 0 <= rubric["partial_min"] < rubric["pass_min"] <= 100
                                or len({d["id"] for d in dimensions}) != len(dimensions)
                                or not any(d["critical"] for d in dimensions)
                                or sum(d["weight"] for d in dimensions) != 100
                                or any(d["weight"] <= 0 or len(d["anchors"]) != 3
                                       or len({normalized(a) for a in d["anchors"] if a.strip()}) != 3 for d in dimensions)):
                            raise ValueError("量表版本、图像、权重、关键项或三级锚点不符")
                    defect = (task, normalized(row["defect"]))
                    identity = (task, source, normalized(case["input"]))
                    if defect in defects or identity in inputs:
                        raise ValueError(f"重复命题或样本，已登记为 {defects.get(defect) or inputs[identity]}")
                    defects[defect] = inputs[identity] = label
                    text = normalized(row["problem"] + row["expectation"])
                    rule = normalized(row["criterion"])
                    for old_label, old_task, old_source, old_rule, old_text in signatures:
                        if task == old_task and ((old_source == source and old_rule == rule)
                                or SequenceMatcher(None, old_text, text, autojunk=False).ratio() >= 0.9):
                            raise ValueError(f"与 {old_label} 重复或高度相似，须合并或明确差异")
                    signatures.append((label, task, source, rule, text))
                    expected = seal(row, bound, files)
                    if row["seal"] != expected:
                        raise ValueError(f"定义、评分器或材料发生变化，复核候选指纹 {expected}")
                    if profile == "paired":
                        if replays is None:
                            replays = read_object(self.registry.with_name("replays.json"))
                        verify_replay(row, replays.get(name, {}), self.repo / PACKS / name)
                    if running and any(s["observed_score"] is not None and
                                       (s["observed_score"] == 1) != s["expected_pass"]
                                       for g in case["grader_ids"] for s in graders[g]["calibration"]):
                        raise ValueError("评分器校准冲突")
                except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError, BadZipFile) as error:
                    issues.append(f"{label}：{error}")
        if full:
            from libs.domain.value_objects.atomic_assessment__valueobject import validate_examples, validate_profile

            profiles = read_object(self.registry.with_name("measurements.json"))
            examples = read_object(self.registry.with_name("measurement_examples.json"))
            if examples.keys() != profiles.keys():
                raise ValueError("测量示例与用例清单不一致")
            mappings = read_object(self.registry.with_name("assessment.json"))
            if (set(profiles) != {r["defect"] for r in rows.values()} or
                    set(mappings) != {k for k, v in profiles.items() if v["method"] == "extract"}):
                raise ValueError("测量与评估配置未覆盖全部在用案例")
            for row in rows.values():
                key = row["defect"]
                validate_profile(row, profiles[key], mappings.get(key, {}))
                ref = (read_object(self.repo / PACKS / row["dataset"] / "reference.json")
                       if profiles[key]["method"] == "inventory" else None)
                validate_examples(row, profiles[key], mappings.get(key, {}), examples[key], ref)
            retired = retired_cases(self.registry)
            historical_packs = {v["row"]["dataset"] for v in retired.values()} - {"starter"}
            for number, record in retired.items():
                if number != record["row"]["id"] or not record["reason"].strip():
                    issues.append("下架记录缺少编号或理由 " + number)
            if set(read_object(self.registry.with_name("image_scopes.json"))) != {
                    row["id"] for row in rows.values() if row["subject"] == "image"}:
                issues.append("图片用途清单与公共用例不符")
            if set(read_object(self.registry.with_name("replays.json"))) != {
                    row["dataset"] for row in rows.values() if row["grader"] == "paired"}:
                issues.append("复跑记录与公共用例不符")
            for missing in sorted(archived.keys() - {"/".join(k) for k in seen}):
                issues.append("缺少历史绑定 " + missing)
            for missing in sorted(rows.keys() - seen):
                issues.append("登记后缺少工作区绑定 " + "/".join(missing))
            folders = {p.name for p in (self.repo / PACKS).iterdir() if p.is_dir()}
            for extra in sorted(folders - {d for d, _ in rows} - historical_packs):
                issues.append("未准入的用例包 " + extra)
        return issues
