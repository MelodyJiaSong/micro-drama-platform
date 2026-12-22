from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from apps.api.container import Container
from libs.application.dtos.rubric__dto import RubricCdto


def main() -> None:
    parser = argparse.ArgumentParser(description="记录观察/测量，执行视觉MVP评分或聚合已导入的独立验收；不调用被测模型。")
    parser.add_argument("operation", choices=["record", "grade", "review", "rubric"])
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--input", type=Path, required=True, help="观察测量、grader 定义或多维评分 JSON")
    parser.add_argument("--evidence-id")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4])
    args = parser.parse_args()
    container = Container()
    container.repo_root_path.override(args.repo_root)
    command = container.eval_suite_command()
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        parser.error("输入必须是JSON对象")
    if args.operation == "rubric":
        result = container.rubric_command().record(args.run_id, RubricCdto.model_validate(data)).to_payload()
    elif args.operation == "record":
        result = command.record_evidence(args.run_id, data)
    else:
        if not args.evidence_id:
            parser.error("grade/review必须指定--evidence-id")
        result = (command.assess_reviewed_evidence if args.operation == "review" else command.assess_evidence)(args.run_id, args.evidence_id, data)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
