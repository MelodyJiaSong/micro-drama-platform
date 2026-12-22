import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

from libs.common.constants import DATA_ROOT


def parse_pages(value: str) -> list[int]:
    pages = set()
    for part in value.split(","):
        bounds = part.strip().split("-", 1)
        start = int(bounds[0])
        end = int(bounds[-1])
        if start < 1 or end < start:
            raise ValueError(f"invalid page range: {part}")
        pages.update(range(start, end + 1))
    return sorted(pages)


def main() -> int:
    parser = argparse.ArgumentParser(description="把武谱指定页渲染为图谱条目")
    parser.add_argument("manual_id")
    parser.add_argument("pages", type=parse_pages)
    parser.add_argument("--data-root", type=Path, default=DATA_ROOT)
    parser.add_argument("--scale-to", type=int, default=1800)
    args = parser.parse_args()
    executable = shutil.which("pdftoppm")
    if not executable:
        raise RuntimeError("pdftoppm not found")
    root = args.data_root.resolve()
    catalog_path = root / "catalog" / "diagram_catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    manual = next(entry for entry in catalog["entries"] if entry["diagram_id"] == args.manual_id and entry["kind"] == "manual")
    pdf_path = root / manual["path"]
    output_dir = pdf_path.parent / f"{args.manual_id}_pages"
    output_dir.mkdir(parents=True, exist_ok=True)
    rendered = []
    with tempfile.TemporaryDirectory(prefix="motion_manual_") as temporary:
        temp_root = Path(temporary)
        temp_pdf = temp_root / "manual.pdf"
        shutil.copyfile(pdf_path, temp_pdf)
        for page in args.pages:
            item_id = f"{args.manual_id}_p{page:04d}"
            image_path = output_dir / f"{item_id}.png"
            temp_base = temp_root / item_id
            subprocess.run([
                executable, "-f", str(page), "-l", str(page), "-singlefile",
                "-scale-to", str(args.scale_to), "-png", str(temp_pdf), str(temp_base),
            ], check=True, capture_output=True)
            shutil.copyfile(temp_base.with_suffix(".png"), image_path)
            image_bytes = image_path.read_bytes()
            if image_bytes[:8] != b"\x89PNG\r\n\x1a\n":
                raise ValueError(f"unexpected renderer output: {image_path}")
            width, height = struct.unpack(">II", image_bytes[16:24])
            entry = {key: value for key, value in manual.items() if key not in {"diagram_id", "kind", "path", "name", "note", "technical", "sha256", "bytes", "download", "retrieved_at"}}
            entry.update({
                "diagram_id": item_id,
                "kind": "manual_page",
                "derived_from": args.manual_id,
                "page": page,
                "name": manual["name"].replace(" · 全册", "") + f" · 第 {page} 页",
                "note": f"{manual['note']} 本页为原册第 {page} 页，可对照原册文字。",
                "path": image_path.relative_to(root).as_posix(),
                "technical": {"width": width, "height": height},
                "sha256": hashlib.sha256(image_bytes).hexdigest(),
                "bytes": len(image_bytes),
            })
            rendered.append(entry)
            print(f"page {page}: {image_path}", flush=True)
    catalog["entries"] = [entry for entry in catalog["entries"] if entry.get("derived_from") != args.manual_id] + rendered
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "manual": args.manual_id, "pages": args.pages, "catalog": str(catalog_path)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
