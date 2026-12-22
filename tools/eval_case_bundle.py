"""Package a self-contained Eval Suite case without changing the frozen Runner input."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path


def documentation(folder: Path) -> dict[str, bytes]:
    raw = (folder / "guide.json").read_bytes()
    guide = json.loads(raw)
    if guide["id"] != folder.name:
        raise ValueError(f"用例与说明不匹配 {folder}")
    lines = [f"# {guide['title']}", "## 测试任务", guide["task"], "## 已知输入", guide["inputs"],
             "## 问题在哪里", guide["problem"], "## Expectation · 期望行为"]
    lines.extend(f"- {item}" for item in guide["expectations"])
    pair = guide["kind"] == "pair"
    if pair:
        lines.extend(["## 对照材料", f"负例（before）　{guide['negative']}", f"正例（after）　{guide['positive']}"])
        lines.extend(f"- {name}　{image}" for name, image in guide["images"].items())
        if guide["imageRole"] == "context":
            lines.append("画面只说明场景。请按下表核对输入文件中的数据。")
    lines.extend(["## Rubric · 评分标准", guide["decision"]])
    for row in guide["rubric"]:
        if guide["kind"] == "review":
            label = "关键项" if row["critical"] else "一般项"
            lines.append(f"### {row['name']} · {row['weight']}% · {label}")
            lines.extend(f"- {n} 分　{text}" for n, text in enumerate(row["anchors"]))
        else:
            lines.extend([f"### {row['name']}", row["standard"]])
            if pair:
                lines.extend([f"- 负例　{row['before']}", f"- 正例　{row['after']}"])
    if "validator" in guide:
        lines.append("## 验证器评分")
        for dim in guide["validator"]["dimensions"]:
            lines.append(f"### {dim['name']} · {dim['observe']}")
            lines.extend(f"- {i * dim['weight'] / 2:g} 分　{text}" for i, text in enumerate(dim["anchors"]))
        if "inventory" in guide:
            lines.append("先判图像类型，再独立计数。Python 对照 reference.json 逐格计分。run.py 仅复核样本规格。")
        else:
            lines.append("先独立观察，再按维度计分，最后由 Python 裁决。run.py 只校验色块，不代表工作流审查结果。")
    lines.extend(["## 判定边界", guide["limits"]])
    if guide.get("literal"):
        lines.extend(["## 样本原文与字段", guide["literal"]])
    if pair:
        lines.extend(["## 本地复核", "依赖见 requirements.txt。解压后在当前目录运行 `python -I run.py`。"
                      "两组输入均在本目录。原始提示词和来源路径仅供核对，不需要访问原项目。"])
    return {"guide.json": raw, "README.md": ("\n\n".join(lines) + "\n").encode()}


def package(folder: Path, check: bool) -> None:
    docs = documentation(folder)
    source = folder / "fixture.zip"
    output = folder / "case.zip"
    with zipfile.ZipFile(source) as frozen:
        if set(docs).intersection(frozen.namelist()):
            raise ValueError(f"原始输入与说明重名 {folder}")
        manifest = "manifest.json" if "run.py" in frozen.namelist() else "files.json"
        hashes = json.loads(frozen.read(manifest))
        if check:
            with zipfile.ZipFile(output) as archive:
                names = archive.namelist()
                if len(names) != len(set(names)) or set(names) != set(frozen.namelist()) | set(docs):
                    raise ValueError(f"压缩包文件列表不符 {folder}")
                for name, value in docs.items():
                    if archive.read(name) != value:
                        raise ValueError(f"说明已过期 {folder / name}")
                if archive.read(manifest) != frozen.read(manifest):
                    raise ValueError(f"原始校验清单变动 {folder}")
                for name, digest in hashes.items():
                    if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                        raise ValueError(f"原始数据变动 {folder / name}")
            return
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        target = Path(temp) / output.name
        shutil.copyfile(source, target)
        with zipfile.ZipFile(target, "a") as archive:
            for name, data in docs.items():
                archive.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)
        target.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", type=Path, nargs="+")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for case in args.folders:
        package(case, args.check)
    print(f"{len(args.folders)} cases {'verified' if args.check else 'packaged'}")
