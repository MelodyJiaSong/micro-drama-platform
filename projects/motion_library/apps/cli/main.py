import argparse
from dataclasses import asdict
import json
import sys

from apps.cli.container import build_container
from libs.common.constants import DATA_ROOT


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="内部武打动作库")
    parser.add_argument("--data-root", default=str(DATA_ROOT))
    subparsers = parser.add_subparsers(dest="operation", required=True)
    subparsers.add_parser("init")
    subparsers.add_parser("status")
    fetch = subparsers.add_parser("fetch")
    fetch.add_argument("--pilot", action="store_true")
    fetch.add_argument("--url", action="append", default=[])
    subparsers.add_parser("probe")
    download = subparsers.add_parser("download")
    download.add_argument("--delay", type=float, default=10.0)
    delete_sources = subparsers.add_parser("delete-sources")
    delete_sources.add_argument("source_ids", nargs="+")
    sheets = subparsers.add_parser("sheets")
    sheets.add_argument("source_id")
    sheets.add_argument("--interval", type=float, default=2.0)
    review_source = subparsers.add_parser("review-source")
    review_source.add_argument("review")
    cut = subparsers.add_parser("cut")
    cut.add_argument("plan")
    delete_clips = subparsers.add_parser("delete-clips")
    delete_clips.add_argument("clip_ids", nargs="+")
    subparsers.add_parser("probe-clips")
    subparsers.add_parser("recipes")
    review_clips = subparsers.add_parser("review-clips")
    review_clips.add_argument("review")
    register_motions = subparsers.add_parser("register-motions")
    register_motions.add_argument("plan")
    review_motions = subparsers.add_parser("review-motions")
    review_motions.add_argument("review")
    args = parser.parse_args()
    container = build_container(args.data_root)
    if args.operation == "init":
        result = container.command().initialize()
    elif args.operation == "fetch":
        result = container.sources().fetch_pilot() if args.pilot else container.sources().fetch(args.url)
    elif args.operation == "probe":
        result = container.sources().probe_all()
    elif args.operation == "download":
        result = container.sources().download_missing(args.delay)
    elif args.operation == "delete-sources":
        result = container.sources().delete(args.source_ids)
    elif args.operation == "sheets":
        result = container.sources().sheets(args.source_id, args.interval)
    elif args.operation == "review-source":
        result = container.sources().review(args.review)
    elif args.operation == "cut":
        result = container.clips().create(args.plan)
    elif args.operation == "delete-clips":
        result = container.clips().delete(args.clip_ids)
    elif args.operation == "probe-clips":
        result = container.clips().probe()
    elif args.operation == "recipes":
        result = container.clips().recipes()
    elif args.operation == "review-clips":
        result = container.clips().review(args.review)
    elif args.operation == "register-motions":
        result = container.motions().register(args.plan)
    elif args.operation == "review-motions":
        result = container.motions().review(args.review)
    else:
        result = container.query().status()
    print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    return 1 if getattr(result, "errors", None) else 0


if __name__ == "__main__":
    raise SystemExit(main())
