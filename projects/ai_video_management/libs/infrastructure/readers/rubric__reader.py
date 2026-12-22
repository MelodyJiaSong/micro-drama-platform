import re

from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader


class RubricReader(EvalSuiteReader):
    def definition(self, dataset: str) -> dict:
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", dataset):
            raise ValueError("案例集编号无效")
        path = self.config_path.parent / "cases" / dataset / "rubric.json"
        return self._read(self.source(path.relative_to(self.repo_root).as_posix()))

    def reviews(self, run_id: str) -> list[dict]:
        records = self._records(run_id, "rubrics")
        if any(len(item["id"]) != 64 for item in records):
            raise ValueError("评分记录摘要缺失")
        return records

    def measurement_records(self, run_id: str) -> list[dict]:
        records = self._records(run_id, "measurements")
        if any(len(r["id"]) != 64 or r["run_id"] != run_id for r in records):
            raise ValueError("原子测量记录标识无效")
        return records
