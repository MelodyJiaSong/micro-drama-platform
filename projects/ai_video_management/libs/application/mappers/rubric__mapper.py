from hashlib import sha256

from libs.application.dtos.rubric__dto import Rubric, RubricCdto
from libs.common.eval_suite import EvalRun
from libs.domain.value_objects.eval_policy__valueobject import digest
from libs.domain.value_objects.rubric__valueobject import RubricValue
from libs.infrastructure.readers.rubric__reader import RubricReader


class RubricMapper:
    def __init__(self, reader: RubricReader) -> None:
        self.reader = reader

    def result(self, run: EvalRun, record: dict) -> dict:
        definition = Rubric.model_validate(record["definition"])
        review = RubricCdto.model_validate(record["review"])
        if record["run_id"] != run["id"] or review.revision != run["revision"]:
            raise ValueError("运行或修订不一致")
        if definition.dataset_id != run["dataset"]["id"] or digest(definition.model_dump()) != review.definition_sha256:
            raise ValueError("评分规则与案例不一致")
        trial, = [t for t in run["trials"] if t["id"] == review.trial_id and t["case_id"] == definition.case_id]
        output = trial["output"]
        if not output or trial["error"] or sha256(output.encode()).hexdigest() != review.output_sha256:
            raise ValueError("执行缺失或原文已变更")
        if (definition.frame not in trial["artifacts"] or not self.reader.artifact_exists(definition.frame)
                or definition.frame_sha256 != run["target"]["parameters"].get("frame_sha256")
                or self.reader.digest(definition.frame) != definition.frame_sha256):
            raise ValueError("冻结图片与被测输入不符")
        context_hash = run["target"]["parameters"].get("context_sha256")
        if context_hash:
            context, = [p for p in trial["artifacts"] if p != definition.frame]
            if not self.reader.artifact_exists(context) or self.reader.digest(context) != context_hash:
                raise ValueError("冻结对照图与被测输入不符")
        return RubricValue(definition.model_dump()).grade(output, review.model_dump()["ratings"])
