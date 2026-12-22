from libs.infrastructure.writers.eval_suite__writer import EvalSuiteWriter


class RubricWriter(EvalSuiteWriter):
    def append(self, record: dict) -> None:
        self._new_record(record["run_id"], "rubrics", record["id"], record)

    def append_measurement(self, record: dict) -> None:
        self._new_record(record["run_id"], "measurements", record["id"], record)
