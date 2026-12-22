"""Check a candidate workspace against the approved fixture registry, without running submissions."""
from pathlib import Path

from libs.domain.entities.eval_workspace__entity import EvalWorkspaceEntity
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.infrastructure.readers.case_admission__reader import CaseAdmission, SUITE, read_object


def main() -> int:
    repo = Path(__file__).resolve().parents[4]
    try:
        workspace = read_object(repo / SUITE / "workspace.json")
        EvalWorkspaceEntity(workspace).validate()
        admission = CaseAdmission(repo)
        issues = admission.audit(workspace, full=True)
        if issues:
            for problem in issues:
                print("BLOCK", problem)
            return 1
        registry = read_object(admission.registry)
        retired = read_object(admission.registry.with_name("retired.json"))
        print(f"通过 {len(registry['cases'])} 条公共用例，下架 {len(retired)} 条非通用用例，隔离 {len(registry['archive'])} 条历史绑定。")
        for label, item in registry["archive"].items():
            print("ARCHIVE", label, item["reason"])
        return 0
    except (OSError, ValueError, EvalSuiteError, TypeError, KeyError) as error:
        print("BLOCK", error)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
