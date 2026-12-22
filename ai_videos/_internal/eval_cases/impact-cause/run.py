"""Use --check and pass the four inputs in story order. Without flags, replay both controls."""
from pathlib import Path
import hashlib
import json
import sys

import re
import unicodedata

MOVES = ['(?:滑向|逼近|冲向)雪墙', '板尖(?:撞上|撞到|撞击)雪墙', '雪板(?:骤停|猛地停住|突然停下)', '身体(?:因惯性|顺势)(?:向前扑|前倾|向前翻)', '双脚(?:离开板面|脱离雪板|离板)', '滑手(?:跌落|摔在|落在)']

def measure(paths: list[Path]) -> dict:
    if len(paths) != 4:
        raise ValueError("本例需传入四段连续提示词，缺段不评分")
    lines = []
    for path in paths:
        parts = path.read_text(encoding="utf-8-sig").splitlines()
        if not any(t.strip() for t in parts):
            raise ValueError("空白提示词")
        lines.extend(t for t in parts if t.strip())
    hits = [None] * len(MOVES)
    for n, line in enumerate(lines, 1):
        line = re.sub(r"“[^”]*”|「[^」]*」|‘[^’]*’|\"[^\"]*\"", "", line)
        line = re.sub(r"\s+", "", unicodedata.normalize("NFKC", line))
        if re.match(r"(?:对白|声音|备注|负面提示|反例|禁止)[:：]", line):
            continue
        for index, rule in enumerate(MOVES):
            for m in re.finditer(rule, line):
                prefix = re.split("[，,。;；!！?？]", line[:m.start()])[-1]
                if re.search(r"并未|没有|禁止|不能|不要|不许|不可|避免|未曾|不曾|不必|别|未|不|如果|假如", prefix):
                    continue
                if hits[index] is None:
                    hits[index] = (n, m.start()+1)
    passed = all(hits) and all(a < b for a, b in zip(hits, hits[1:]))
    return {"pass": passed, "matched_at_line_column": hits}

def inputs(side: Path) -> list[Path]:
    paths = sorted(side.glob("??.txt"))
    literal = "\n".join(t.read_text(encoding="utf8") for t in paths)
    if literal != json.loads((side/"input.json").read_text(encoding="utf8"))["text"]:
        raise ValueError("页面原文与样本不一致")
    return paths

def main() -> None:
    if len(sys.argv)>1:
        if sys.argv[1] != "--check":
            raise SystemExit("usage: python -I run.py --check FILE ...")
        print(json.dumps(measure([Path(p) for p in sys.argv[2:]])))
        return
    root = Path(__file__).resolve().parent
    for name, expected in json.loads((root/"manifest.json").read_text(encoding="utf8")).items():
        p = root/name
        if p.is_symlink() or not p.resolve().is_relative_to(root) or hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            raise ValueError("样本被修改 "+name)
    result = {k: measure(inputs(root/k))["pass"] for k in ("before","after")}
    print(json.dumps(result,sort_keys=True))
    if result != {"before":False,"after":True}:
        raise SystemExit("control mismatch")

if __name__ == "__main__":
    main()
