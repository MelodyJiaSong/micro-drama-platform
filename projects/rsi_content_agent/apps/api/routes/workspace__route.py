from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field, ConfigDict
from dependency_injector.wiring import inject, Provide
from projects.rsi_content_agent.apps.api.container import Container
from projects.rsi_content_agent.libs.application.commands.workspace__command import WorkspaceCommand
from projects.rsi_content_agent.libs.application.queries.workspace__query import WorkspaceQuery

router = APIRouter(prefix='/api')
Command = Annotated[WorkspaceCommand, Depends(Provide[Container.workspace])]
QueryDep = Annotated[WorkspaceQuery, Depends(Provide[Container.query])]
MemoryDep = Annotated[object, Depends(Provide[Container.memory])]
MemoryReadDep = Annotated[object, Depends(Provide[Container.memory_reader])]

class StrictBody(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)

class TaskBody(StrictBody):
    kind: str
    method: str = Field(default='', max_length=40)
    holdout: bool = False
    prompt: str = ''
    key: str = ''
    scope: str = 'repository'

class SourceBody(StrictBody):
    path: str = Field(min_length=1, max_length=1000)

class SettingsBody(StrictBody):
    paused: bool
    daily_calls: int = Field(ge=0, le=20)

class ScheduleBody(StrictBody):
    enabled: bool
    interval: int = Field(ge=300, le=604800)

class FeedbackBody(StrictBody):
    decision_id: str
    rating: int
    text: str = Field(min_length=1, max_length=4000)

@router.get('/state')
@inject
def state(query: QueryDep):
    return query.snapshot().data

@router.get('/events')
@inject
def events(query: QueryDep, before: int | None = Query(default=None, ge=1)):
    return query.audit(before).data

@router.get('/requests')
@inject
def requests(query: QueryDep, offset: int = Query(default=0, ge=0)):
    return query.requests(offset).data

@router.get('/search')
@inject
def search(query: QueryDep, q: str = Query(max_length=2000)):
    return query.search(q).data

@router.get('/revisions/{revision_id}')
@inject
def revision(revision_id: str, query: QueryDep):
    return query.revision(revision_id).data

@router.post('/tasks', status_code=202)
@inject
def task(body: TaskBody, command: Command):
    return command.enqueue(body.kind, body.prompt, body.key, body.scope, body.method, body.holdout).data

@router.post('/sources')
@inject
def import_source(body: SourceBody, command: Command):
    return command.import_source(body.path).data

@router.post('/settings')
@inject
def settings(body: SettingsBody, command: Command):
    return command.configure(body.paused, body.daily_calls).data

@router.post('/schedules/{kind}')
@inject
def schedule(kind: str, body: ScheduleBody, command: Command):
    return command.schedule(kind, body.enabled, body.interval).data

@router.post('/feedback')
@inject
def feedback(body: FeedbackBody, command: Command):
    return command.feedback(body.decision_id, body.rating, body.text).data

@router.post('/versions/{version_id}/activate')
@inject
def activate(version_id: str, command: Command):
    return command.activate(version_id).data

@router.post('/tasks/{run_id}/cancel')
@inject
def cancel(run_id: str, command: Command):
    return command.cancel(run_id).data

class ReviewBody(StrictBody):
    action: str
    scope: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=12000)

class RecallBody(StrictBody):
    scope: str = Field(default='repository', max_length=200)
    query: str = Field(min_length=1, max_length=2000)
    session: str = Field(default='', max_length=200)
    consumer: str = Field(default='ui', max_length=120)

@router.get('/memory')
@inject
def memory_summary(memory: MemoryDep, reader: MemoryReadDep):
    return memory.overview()

@router.get('/memory/page/{kind}')
@inject
def memory_page(kind: str, reader: MemoryReadDep, session: str = Query(default='', max_length=200), q: str = Query(default='', max_length=2000), before: int | None = Query(default=None, ge=1)):
    return {'items': reader.page(kind, session, q, before)}

@router.get('/memory/items/{memory_id}')
@inject
def memory_detail(memory_id: str, memory: MemoryDep):
    return memory.detail(memory_id)

@router.post('/memory/items/{memory_id}')
@inject
def memory_review(memory_id: str, body: ReviewBody, memory: MemoryDep):
    return memory.review(memory_id, body.action, body.scope, body.text)

@router.post('/memory/recall')
@inject
def memory_recall(body: RecallBody, memory: MemoryDep):
    return memory.recall(body.scope, body.query, body.session, body.consumer)

@router.post('/memory/retry')
@inject
def memory_retry(memory: MemoryDep, command: Command):
    result = memory.retry_failed()
    result['run'] = command.enqueue('collect').data
    return result



class ScopedBody(StrictBody):
    scope: str = Field(default='repository', min_length=1, max_length=200)


class ObservationBody(ScopedBody):
    topic: str = Field(min_length=1, max_length=2000)
    text: str = Field(min_length=1, max_length=4000)


class VoteBody(ScopedBody):
    choice: Literal['a', 'b', 'both', 'neither', 'unsure']
    note: str = Field(default='', max_length=1200)


class VersionBody(ScopedBody):
    action: Literal['restore', 'retire', 'adopt']
    expected: str


class AudienceBody(ScopedBody):
    source: str = Field(min_length=1, max_length=500)
    side: Literal['a', 'b']
    window: str = Field(min_length=1, max_length=120)
    views: int = Field(ge=0, le=10**12)
    average_seconds: float | None = Field(default=None, ge=0, le=86400, allow_inf_nan=False)
    metrics: dict[Literal['ctr','retention3','completion','share','save','subscribe'], Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]]
    note: str = Field(default='', max_length=1000)


class ProposalBody(ScopedBody):
    topic: str = Field(min_length=1, max_length=2000)
    source: str = Field(min_length=1, max_length=500)
    hypothesis: str
    approach: str
    counterexample: str
    baseline: str
    candidate: str


@router.get('/learning')
@inject
def learning(command: Command, scope: str = Query(default='repository', max_length=200)):
    return command.learning.view(scope)


@router.post('/learning/observations')
@inject
def observe(body: ObservationBody, command: Command):
    return command.learning.observe(**body.model_dump(), source='direct')


@router.post('/learning/import')
@inject
def proposals(body: ProposalBody, command: Command):
    if not body.source.strip():
        raise ValueError('请标注两份提案的来源')
    plan = command.learning.plan(body.scope, body.topic)
    plan.update(branch='import', method='', approach='')
    return command.learning.commit(plan, body.model_dump(), dict(origin='import', source=body.source))


@router.post('/learning/pairs/{pair}/vote')
@inject
def vote(pair: str, body: VoteBody, command: Command):
    return command.learning.vote(pair=pair, **body.model_dump())


@router.post('/learning/pairs/{pair}/withdraw')
@inject
def withdraw(pair: str, body: ScopedBody, command: Command):
    return command.learning.withdraw(body.scope, pair)


@router.post('/learning/pairs/{pair}/audience')
@inject
def audience(pair: str, body: AudienceBody, command: Command):
    return command.learning.audience(pair=pair, **body.model_dump())


@router.post('/learning/methods/{method}')
@inject
def method_change(method: str, body: VersionBody, command: Command):
    return command.learning.change(method=method, **body.model_dump())
