"""Trusted controller only. Build one closed input per invocation, never a runner directory."""
import argparse
from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from secrets import SystemRandom

from PIL import Image

from libs.domain.value_objects.eval_policy__valueobject import unique_object, reject_constant
from libs.infrastructure.readers.case_admission__reader import (
    CaseAdmission, PACKS, SUITE, load_catalog, read_object, verify_pack,
)

REPO = Path(__file__).resolve().parents[4]


class Blocked(ValueError):
    pass


def encode(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf8")


def _image(raw):
    # Only decoded pixels may cross the boundary. Drop names, comments, EXIF and ancillary chunks.
    with Image.open(BytesIO(raw)) as image:
        if image.format != "PNG" or image.n_frames != 1 or image.mode not in ("RGB", "RGBA"):
            raise Blocked("不支持的原图格式")
        if image.mode == "RGBA" and image.getchannel("A").getextrema() != (255, 255):
            raise Blocked("透明图需单独审核")
        pixels = image.convert("RGB")
        pixels.info.clear()
        buf = BytesIO()
        pixels.save(buf, format="PNG")
    return b64encode(buf.getvalue()).decode("ascii")


def _read(folder, files, name):
    path = folder / name
    if (name not in files or path.is_symlink() or path.resolve() != path.absolute()
            or not path.resolve().is_relative_to(folder.resolve()) or path.stat().st_nlink != 1):
        raise Blocked("输入引用越界或未登记")
    data = path.read_bytes()
    if sha256(data).hexdigest() != files[name]:
        raise Blocked("冻结材料有变更")
    return data


def project(folder, files, side):
    """Use reviewed per-format projections. Never serialize a case, workspace target or input.json wholesale."""
    name = folder.name
    if side not in ("before", "after"):
        raise Blocked("无效样本")
    prefix = side + "/"

    def read(key):
        return _read(folder, files, prefix + key)

    if name in ("clean-plate", "st2_v2", "set-match", "gesture-aim", "prop-chroma", "fixed-aperture", "face-across-cut", "support-contact", "cue-lost", "cue-spill", "pulse-held", "appearance-slot", "grip-side", "bag-side", "relative-height", "fixed-pair", "debris-reset", "path-insert", "guide-spill"):
        if name == "st2_v2":
            raw = _read(folder, files, "B.png" if side == "before" else "A.png")
        else:
            raw = read("picture.png")
        result = {"image": _image(raw)}
        if name == "clean-plate":
            result["use"] = "clean_plate"
        if name in ("set-match", "prop-chroma", "fixed-aperture", "face-across-cut", "support-contact", "cue-lost", "cue-spill", "pulse-held", "appearance-slot", "grip-side", "bag-side", "relative-height", "fixed-pair", "debris-reset", "path-insert", "guide-spill"):
            result["reference"] = _image(read("reference.png"))
            if result["image"] == result["reference"]:
                raise Blocked("待测图与基准图像素完全相同，不能验证独立画面的色彩连续性")
        return result

    text_only = ("accident-logic", "target-side", "prop-description", "object-place", "address-cue", "look-target", "pose-match",
                 "acting-exclusion", "occupied-view", "sky-continuity", "action-permission", "unanswered-decision", "cue-before-reach", "effect-before-cause", "break-extent", "source-credit", "action-twice", "route-cut", "missing-transfer", "foley-hit")
    if name not in (*text_only, "take-order", "asset-origin", "board-disguise", "pack-files"):
        raise Blocked("该用例没有已审核的独立双侧输入")
    data = json.loads(read("input.json"), object_pairs_hook=unique_object, parse_constant=reject_constant)
    if name in text_only:
        return {"text": data["text"]}
    if name == "take-order":
        shots = {}

        def shot(key):
            return shots.setdefault(key, len(shots) + 1)

        return {"order": [shot(k) for k in data["order"]], "groups": [
            {"shots": [shot(k) for k in g["shots"]], "duration": g["duration"]} for g in data["groups"]
        ]}
    # Use opaque within-sample aliases. Identity and equality matter, original paths and hashes do not.
    aliases = {}

    def token(value):
        return aliases.setdefault(value, len(aliases) + 1)

    def content(path):
        return token(("content", sha256(read(path)).hexdigest()))

    paths = sorted(p[len(prefix + "pack/"):] for p in files if p.startswith(prefix + "pack/"))
    if name == "asset-origin":
        return {"permissions": [[content(p), use] for p, use in data["permissions"].items()],
                "submitted": [[content("pack/" + r["file"]), r["use"]] for r in data["refs"]]}
    if name == "board-disguise":
        return {"review": [content(p) for p in data["review"]],
                "submitted": [content("pack/" + p) for p in paths]}

    def entry(p):
        return token(("path", p))

    return {"required": [entry("manifest.json"), entry("prompt.txt")],
            "declared": [[entry(r["file"]), entry(r["upload"]), token(("content", r["sha256"]))]
                         for r in data["refs"]],
            "actual": [[entry(p), content("pack/" + p)] for p in paths]}


def packets(repo, row):
    folder = repo / PACKS / row["dataset"]
    pins = read_object(repo / SUITE / "blind_inputs.json").get(row["id"])
    if not pins or pins["seal"] != row["seal"]:
        if row["dataset"] == "set-match":
            raise Blocked("当前版本的正例复用了基准图，仅允许程序校准")
        raise Blocked("该版本没有已审核的独立双侧输入")
    files = verify_pack(folder, True)
    result = []
    for side in ("before", "after"):
        packet = encode(project(folder, files, side))
        if sha256(packet).hexdigest() != pins[side]:
            raise Blocked("实际送审内容与批准的输入不符")
        result.append((side, packet))
    if result[0][1] == result[1][1]:
        raise Blocked("正反例实际输入相同")
    SystemRandom().shuffle(result)
    return result


def preflight(repo, case_id=None):
    guard = CaseAdmission(repo)
    guard.require(read_object(repo / SUITE / "workspace.json"), full=True)
    rows = [r for r in load_catalog(guard.registry)["cases"] if not case_id or r["id"] == case_id]
    if not rows:
        raise Blocked("当前没有该在架用例")
    report = {}
    for row in rows:
        try:
            pair = packets(repo, row)
            report[row["id"]] = {"input": "ready", "digests": sorted(sha256(b).hexdigest() for _, b in pair)}
        except Blocked as exc:
            report[row["id"]] = {"input": "blocked", "reason": str(exc)}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case")
    parser.add_argument("--check", action="store_true", help="只核验代理可见内容，不发送请求")
    args = parser.parse_args()
    result = preflight(REPO, args.case)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not args.check:
        parser.error("此命令只做 --check，禁止向共享工作区 Agent 派发。已接入用例请运行 apps.case_admission_job.isolated_run")
    if args.case and result[args.case]["input"] != "ready":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
