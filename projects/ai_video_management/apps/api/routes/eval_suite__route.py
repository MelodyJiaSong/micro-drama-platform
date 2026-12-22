from __future__ import annotations

from typing import Annotated, Literal, cast

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field

from apps.api.container import Container
from libs.application.commands.rubric__command import RubricCommand
from libs.application.dtos.rubric__dto import RubricCdto
from libs.application.queries.rubric__query import RubricQuery
from libs.application.commands.eval_suite__command import EvalSuiteCommand
from libs.application.queries.eval_suite__query import EvalSuiteQuery
from libs.common.eval_suite import EvalWorkspace, GraderKind

router = APIRouter(prefix="/api/evals", tags=["Eval Suite"])
Identifier = Annotated[str, Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")]
Text = Annotated[str, Field(max_length=200000)]
Name = Annotated[str, Field(min_length=1, max_length=200)]
Score = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Nonnegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]


class EvalBody(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)


class CaseBody(EvalBody):
    assertion: str = ""
    id: Identifier
    name: Name
    input: Text
    reference: Text = ""
    tags: list[Annotated[str, Field(max_length=250)]] = Field(default_factory=list, max_length=50)
    split: Literal["development", "holdout", "regression"] = "development"
    grader_ids: list[Identifier] = Field(min_length=1, max_length=50)


class DatasetBody(EvalBody):
    id: Identifier
    name: Name
    description: Text = ""
    version: Name
    cases: list[CaseBody] = Field(default_factory=list, max_length=1000)


class TargetBody(EvalBody):
    id: Identifier
    name: Name
    version: Name
    provider: Name
    model: Name
    prompt: Text = ""
    tools: list[Name] = Field(default_factory=list, max_length=100)
    parameters: dict = Field(default_factory=dict)
    notes: Text = ""


class CalibrationBody(EvalBody):
    id: Identifier
    output: Text
    reference: Text = ""
    expected_pass: bool
    observed_score: Score | None = None
    evidence: Text = ""


class GraderBody(EvalBody):
    id: Identifier
    name: Name
    kind: GraderKind
    rule: Text = ""
    rubric: Text = ""
    threshold: Score = 1
    weight: Annotated[float, Field(gt=0, le=100, allow_inf_nan=False)] = 1
    critical: bool = False
    calibration: list[CalibrationBody] = Field(default_factory=list, max_length=200)


class WorkspaceBody(EvalBody):
    revision: int = Field(ge=0)
    datasets: list[DatasetBody] = Field(max_length=100)
    targets: list[TargetBody] = Field(max_length=100)
    graders: list[GraderBody] = Field(max_length=100)


class RunBody(EvalBody):
    name: Name
    dataset_id: Identifier
    task: Literal["detection", "production", "acceptance", "structure", "observation"] | None = None
    target_id: Identifier
    split: Literal["all", "development", "holdout", "regression"] = "development"
    repetitions: int = Field(default=1, ge=1, le=20)
    pass_threshold: Score = 1
    workspace_revision: int = Field(ge=0)


class OutputBody(EvalBody):
    trial_id: Annotated[str, Field(min_length=1, max_length=100)]
    output: Text | None = None
    error: Text = ""
    trace: Text = ""
    artifacts: list[Annotated[str, Field(max_length=2000)]] = Field(default_factory=list, max_length=100)
    latency_ms: Nonnegative | None = None
    cost: Nonnegative | None = None


class ImportBody(EvalBody):
    revision: int = Field(ge=1)
    outputs: list[OutputBody] = Field(min_length=1, max_length=500)


class ReviewBody(EvalBody):
    revision: int = Field(ge=1)
    trial_id: str
    grader_id: Identifier
    score: Score
    evidence: Annotated[str, Field(min_length=1, max_length=200000)]
    reviewer: Name


class ActionBody(EvalBody):
    revision: int = Field(ge=1)
    action: Literal["pause", "resume", "cancel", "retry"]
    trial_id: str = ""


class RegressionBody(EvalBody):
    trial_id: str
    dataset_id: Identifier
    workspace_revision: int = Field(ge=0)


@router.get("")
@inject
def workspace(query: EvalSuiteQuery = Depends(Provide[Container.eval_suite_query])) -> dict:
    return query.workspace().to_payload()


@router.put("/workspace")
@inject
def save_workspace(body: WorkspaceBody, command: EvalSuiteCommand = Depends(Provide[Container.eval_suite_command])) -> dict:
    return command.save(cast(EvalWorkspace, body.model_dump()))


@router.post("/runs")
@inject
def create_run(body: RunBody, command: EvalSuiteCommand = Depends(Provide[Container.eval_suite_command])) -> dict:
    return command.create(**body.model_dump())


@router.post("/calibrate")
@inject
def calibrate(body: GraderBody, command: EvalSuiteCommand = Depends(Provide[Container.eval_suite_command])) -> dict:
    return command.calibrate(body.model_dump())


@router.get("/runs/{run_id}")
@inject
def read_run(run_id: str, baseline: str = Query(""), query: RubricQuery = Depends(Provide[Container.rubric_query])) -> dict:
    return query.run(run_id, baseline).to_payload()


@router.get("/rubrics/{dataset}")
@inject
def rubric_definition(dataset: Identifier, query: RubricQuery = Depends(Provide[Container.rubric_query])) -> dict:
    return query.definition(dataset).to_payload()


class MeasurementBody(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    trial_id: str = Field(min_length=1, max_length=160)
    observer: str = Field(min_length=1, max_length=160)
    output_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    units: dict[str, list[str] | None]


@router.post("/runs/{run_id}/measurements")
@inject
def measure_output(run_id: str, body: MeasurementBody, command: RubricCommand = Depends(Provide[Container.rubric_command])) -> dict:
    return command.record_measurement(run_id, **body.model_dump()).to_payload()


@router.post("/runs/{run_id}/rubrics")
@inject
def rubric_review(run_id: str, body: RubricCdto, command: RubricCommand = Depends(Provide[Container.rubric_command])) -> dict:
    return command.record(run_id, body).to_payload()


@router.post("/runs/{run_id}/outputs")
@inject
def submit_outputs(run_id: str, body: ImportBody, command: EvalSuiteCommand = Depends(Provide[Container.eval_suite_command])) -> dict:
    return command.submit(run_id, body.revision, [output.model_dump() for output in body.outputs])


@router.get("/runs/{run_id}/history")
@inject
def run_history(run_id: str, query: EvalSuiteQuery = Depends(Provide[Container.eval_suite_query])) -> dict:
    return query.history(run_id).to_payload()


@router.post("/runs/{run_id}/reviews")
@inject
def submit_review(run_id: str, body: ReviewBody, command: EvalSuiteCommand = Depends(Provide[Container.eval_suite_command])) -> dict:
    return command.review(run_id, **body.model_dump())


@router.post("/runs/{run_id}/actions")
@inject
def action(run_id: str, body: ActionBody, command: EvalSuiteCommand = Depends(Provide[Container.eval_suite_command])) -> dict:
    return command.action(run_id, **body.model_dump())


@router.post("/runs/{run_id}/regression")
@inject
def regression(run_id: str, body: RegressionBody, command: EvalSuiteCommand = Depends(Provide[Container.eval_suite_command])) -> dict:
    return command.regression(run_id, **body.model_dump())
