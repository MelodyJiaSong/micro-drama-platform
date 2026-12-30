from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import pytest
from fastapi.testclient import TestClient

from projects.rsi_content_agent.libs.infrastructure.clients.database__client import DatabaseClient
from projects.rsi_content_agent.libs.infrastructure.clients.lease__client import LeaseClient
from projects.rsi_content_agent.libs.infrastructure.readers.state__reader import StateReader
from projects.rsi_content_agent.libs.infrastructure.readers.source__reader import SourceReader
from projects.rsi_content_agent.libs.infrastructure.writers.state__writer import StateWriter
from projects.rsi_content_agent.libs.infrastructure.writers.source__writer import SourceWriter
from projects.rsi_content_agent.libs.application.commands.workspace__command import WorkspaceCommand
from projects.rsi_content_agent.libs.application.queries.workspace__query import WorkspaceQuery
from projects.rsi_content_agent.libs.domain.entities.agent__entity import AgentEntity

class FakeBrain:
    """Only used by tests; never wired into the running application."""
    def __init__(self):
        self.calls = []
        self.mutate = None
        self.invalid = False

    def available(self):
        return True

    def complete(self, prompt, schema, run_id):
        self.calls.append(prompt)
        if self.mutate:
            self.mutate()
        if 'strategy' in schema['properties']:
            answer = {'strategy': {'title_weight': 2, 'graph_weight': 1, 'max_evidence': 6}, 'hypothesis': '测试候选', 'limitations': '仅测试'}
        else:
            payload = json.loads(prompt[prompt.index('\n')+1:])
            answer = {'summary': '测试建议', 'alternatives': ['A','B'], 'chosen': 'A', 'rationale': '测试依据',
                      'sources': ['forged'] if self.invalid else [payload['evidence'][0]['id']], 'uncertainties': ['测试未决项'], 'artifact': '测试产物'}
        return {'answer': answer, 'usage': {'calls': 1, 'tokens': None, 'cost': None}}

@pytest.fixture
def workspace(tmp_path):
    root = tmp_path / 'repo'
    root.mkdir()
    paths = ('AGENTS.md', 'story-audience.md', 'story-characters.md', 'story-structure.md', 'filming.md', 'sound.md', 'prompts.md', 'media_generation_service.md')
    for path in paths:
        (root/path).write_text('# ' + path + '\n\n观众 人物 剧情 声音 prompt 短剧\n\n[规则](AGENTS.md)\n', encoding='utf-8')
    state = tmp_path / 'state'
    db = DatabaseClient(state)
    reader, writer = StateReader(db), StateWriter(db)
    source = SourceReader(root, paths, state)
    brain = FakeBrain()
    cmd = WorkspaceCommand(reader, writer, source, brain, SourceWriter(root, state))
    cmd.initialize()
    cmd.process_next()
    return cmd

def test_document_history_graph_expiry_and_missing_source(workspace):
    c=workspace
    assert len(c.reader.all('documents'))==8
    assert len(c.reader.all('edges'))==7
    path=c.sources.root/'story-audience.md'
    original=next(d for d in c.reader.all('documents') if d['path']==path.name)
    path.write_text('# 观众\n新知识，不再引用入口',encoding='utf-8')
    c._sync()
    current=c.reader.get('documents', original['id'])
    assert current['revision']==2 and current['sha']!=original['sha']
    assert len([r for r in c.reader.all('revisions') if r['document_id']==current['id']])==2
    assert next(e for e in c.reader.all('edges') if e['source']==current['id'])['status']=='expired'
    path.unlink()
    c._sync()
    assert c.reader.get('documents',original['id'])['status']=='missing'
    assert len([r for r in c.reader.all('revisions') if r['document_id']==current['id']])==2

def test_idempotency_and_restart_no_implicit_retry(workspace):
    c=workspace
    first=c.enqueue('think','观众体验','request-1').data
    assert c.enqueue('think','观众体验','request-1').data['id']==first['id']
    with pytest.raises(ValueError):
        c.enqueue('think','换一个目标','request-1')
    with c.database.connect(True) as db:
        c.writer.put('runs',{**first,'status':'running'},db)
    c.initialize()
    assert c.reader.get('runs',first['id'])['status']=='interrupted'
    assert c.brain.calls==[]

def test_budget_reservation_is_atomic_and_persists(workspace):
    c=workspace
    c.configure(False,2)
    def reserve(i):
        try:
            c._reserve_call(str(i))
            return True
        except ValueError:
            return False
    with ThreadPoolExecutor(max_workers=8) as pool:
        outcomes=list(pool.map(reserve,range(12)))
    assert sum(outcomes)==2
    assert c.reader.all('usage')[0]['calls']==2
    assert StateReader(DatabaseClient(c.database.directory)).all('usage')[0]['calls']==2

def test_memory_schedule_is_twice_daily_and_restart_does_not_add_collection(workspace):
    c=workspace
    c.memory=object()
    c.initialize()
    for kind in ('collect','learn'):
        assert c.reader.get('schedules',kind)['interval']==43200
    assert not [r for r in c.reader.all('runs') if r['kind']=='collect']
    due=c.reader.get('schedules','collect')['next_due']
    c.initialize()
    assert c.reader.get('schedules','collect')['next_due']==due
    assert not [r for r in c.reader.all('runs') if r['kind']=='collect']

def test_real_task_boundary_citations_feedback_and_scope(workspace):
    c=workspace
    run=c.enqueue('think','观众 人物 体验','think-1').data
    assert c.process_next()
    assert c.reader.get('runs',run['id'])['status']=='succeeded'
    decision=c.reader.all('decisions')[0]
    assert decision['evidence'] and decision['answer']['sources']
    c.feedback(decision['id'],-1,'人物不要机械复述规则')
    c.enqueue('think','人物 短剧','think-2')
    c.process_next()
    assert '人物不要机械复述规则' in c.brain.calls[-1]
    with pytest.raises(ValueError):
        c.enqueue('think','人物','scope-1','drama:unknown')

def test_forged_citation_fails_without_a_decision(workspace):
    c=workspace
    c.brain.invalid=True
    run=c.enqueue('think','观众','bad').data
    c.process_next()
    assert c.reader.get('runs',run['id'])['status']=='failed'
    assert c.reader.all('decisions')==[]

def test_evolution_keeps_holdout_out_of_model_context(workspace):
    c=workspace
    run=c.enqueue('evolve',key='evolve-1').data
    c.process_next()
    assert c.reader.get('runs',run['id'])['status']=='succeeded'
    from projects.rsi_content_agent.libs.common.benchmark import CASES
    for split,question,_ in CASES:
        if split=='holdout':
            assert question not in c.brain.calls[0]
    experiment=c.reader.all('experiments')[0]
    assert len(experiment['candidate']['rows'])==10
    assert sum(v['active'] for v in c.reader.all('versions'))==1

def test_promotion_checks_per_case_and_live_source_change():
    d=AgentEntity()
    baseline={'dev':.5,'holdout':.5,'holdout_rows':[.4,.6]}
    better={'dev':.6,'holdout':.5,'holdout_rows':[.5,.5]}
    assert not d.promotion_reason(baseline,better,True)[0]
    better['holdout_rows']=[.4,.6]
    assert d.promotion_reason(baseline,better,True)[0]
    assert not d.promotion_reason(baseline,better,False)[0]
    for invalid in [{'title_weight':float('nan'),'graph_weight':1,'max_evidence':5},{'title_weight':1,'graph_weight':1,'max_evidence':5,'prompt':'bypass'},{'title_weight':1,'graph_weight':1,'max_evidence':True}]:
        with pytest.raises(ValueError):
            d.validate_strategy(invalid)

def test_sources_mutating_during_experiment_block_promotion(workspace):
    c=workspace
    c.brain.mutate=lambda:(c.sources.root/'AGENTS.md').write_text('changed',encoding='utf-8')
    c.enqueue('evolve',key='mutation')
    c.process_next()
    exp=c.reader.all('experiments')[0]
    assert exp['status']=='rejected' and '证据源变化' in exp['reason']
    with pytest.raises(ValueError):
        c.activate(exp['candidate_id'])

def test_schedule_pause_coalesces_and_no_duplicates(workspace):
    c=workspace
    with c.database.connect(True) as db:
        c.writer.put('schedules',{'id':'evolve','enabled':True,'interval':86400,'next_due':1},db)
    c.configure(True,2)
    c.tick()
    assert not any(r['kind']=='evolve' for r in c.reader.all('runs'))
    c.configure(False,2)
    c.tick();c.tick()
    assert len([r for r in c.reader.all('runs') if r['kind']=='evolve'])==1
    run=next(r for r in c.reader.all('runs') if r['kind']=='evolve')
    c.cancel(run['id'])
    assert c.reader.get('runs',run['id'])['status']=='cancelled'

def test_path_traversal_and_retired_drama_rejected(workspace):
    c=workspace
    for path in ['../private.txt','.codex/config.toml','AGENTS.md']:
        with pytest.raises(ValueError):
            c.import_source(path)
    area=c.sources.root/'ai_videos/demo'
    area.mkdir(parents=True)
    (area/'README.md').write_text('# 示例剧\n独有剧情记忆',encoding='utf-8')
    c.import_source('ai_videos/demo/README.md')
    c.process_next()
    assert any(d['scope']=='drama:demo' for d in c.reader.all('documents'))
    c.enqueue('think','独有剧情记忆','public')
    c.process_next()
    assert not any('独有剧情记忆' in json.dumps(d['evidence'],ensure_ascii=False) for d in c.reader.all('decisions'))
    (area/'OBSOLETE.md').write_text('retired')
    with pytest.raises(ValueError):
        c.import_source('ai_videos/demo/README.md')
    c._sync()
    assert next(d for d in c.reader.all('documents') if d['scope']=='drama:demo')['status']=='retired'

def test_audit_chain_and_process_lock(workspace):
    c=workspace
    previous='0'*64
    for row in reversed(c.reader.events(10000)):
        body=json.dumps(row['body'],ensure_ascii=False,sort_keys=True)
        assert row['previous']==previous
        assert row['hash']==hashlib.sha256((previous+row['time']+row['type']+body).encode()).hexdigest()
        previous=row['hash']
    first,second=LeaseClient(c.database.directory),LeaseClient(c.database.directory)
    first.acquire()
    try:
        with pytest.raises(RuntimeError):
            second.acquire()
    finally:
        first.release()
    second.acquire();second.release()

def test_http_origin_validation_and_full_snapshot(workspace):
    from projects.rsi_content_agent.apps.api.container import Container
    from projects.rsi_content_agent.apps.api.main import create_app
    c=Container()
    c.workspace.override(workspace)
    c.query.override(WorkspaceQuery(workspace.reader,workspace.sources,workspace.brain))
    app=create_app(c,worker_enabled=False)
    with TestClient(app,base_url='http://127.0.0.1:8790') as client:
        assert client.get('/api/state').status_code==200
        assert client.get('/api/state',headers={'host':'evil.example'}).status_code==403
        assert client.post('/api/tasks',json={'kind':'think','prompt':'观众'}).status_code==403
        headers={'X-RSI-Client':'local-ui','Origin':'https://evil.example'}
        assert client.post('/api/tasks',json={'kind':'sync'},headers=headers).status_code==403
        headers={'X-RSI-Client':'local-ui','Origin':'http://127.0.0.1:8790'}
        assert client.post('/api/tasks',json={'kind':'sync','extra':'not allowed'},headers=headers).status_code==422
        r=client.post('/api/tasks',json={'kind':'think','prompt':'观众'},headers=headers)
        assert r.status_code==202
        assert r.json()['status']=='queued'
        doc=client.get('/api/state').json()['revisions'][0]
        assert 'text' in client.get('/api/revisions/'+doc['id']).json()
        records=client.get('/api/state').json()['events']
        assert all(e['seq']<records[1]['seq'] for e in client.get('/api/events?before='+str(records[1]['seq'])).json()['events'])
        assert client.get('/api/requests?offset=0').json()['text']==''
        assert client.get('/api/requests?offset=-1').status_code==422


@pytest.mark.parametrize("name", ["README.md", "workflow.json", "story.json"])
def test_only_current_creation_documents_are_importable(workspace, name):
    c = workspace
    path = f"ai_videos/demo/episodes/ep01/{name}"
    file = c.sources.root / path
    file.parent.mkdir(parents=True)
    file.write_text("# 试读" if name.endswith(".md") else "{}", encoding="utf-8")
    c.import_source(path)
    c.process_next()
    doc = next(d for d in c.reader.all("documents") if d["path"] == path)
    assert (doc["scope"], doc["status"]) == ("drama:demo", "current")


@pytest.mark.parametrize("name", ["filming.json", "prompts.json"])
def test_retired_import_cannot_reenter_from_saved_list(workspace, name):
    c = workspace
    path = f"ai_videos/demo/episodes/ep01/{name}"
    file = c.sources.root / path
    file.parent.mkdir(parents=True)
    file.write_bytes(b"\xff\xff")  # A retired input must be rejected before decoding.
    with pytest.raises(ValueError, match=r"README\.md、workflow\.json、story\.json"):
        c.import_source(path)
    manifest = c.sources.directory / "sources.json"
    assert not manifest.exists()
    manifest.write_text(json.dumps([path]), encoding="utf-8")
    assert c.sources.read(path) == {"path": path, "status": "retired"}
    c._sync()
    assert next(d for d in c.reader.all("documents") if d["path"] == path)["status"] == "retired"
    with pytest.raises(ValueError, match="尚未导入知识"):
        c.enqueue("think", "本剧资料", "retired", "drama:demo")
    assert not c.brain.calls


def test_removed_import_expires_links_and_preserves_history_before_model_task(workspace):
    c = workspace
    path = "ai_videos/demo/README.md"
    file = c.sources.root / path
    file.parent.mkdir(parents=True)
    file.write_text("# 试读\n[入口](../../AGENTS.md)", encoding="utf-8")
    c.import_source(path)
    c.process_next()
    doc = next(d for d in c.reader.all("documents") if d["path"] == path)
    link = next(e for e in c.reader.all("edges") if e["source"] == doc["id"])
    run = c.enqueue("think", "检查旧资料", "queued", "drama:demo").data
    (c.sources.directory / "sources.json").write_text("[]", encoding="utf-8")
    c.process_next()
    assert c.reader.get("runs", run["id"])["status"] == "failed"
    assert not c.brain.calls
    assert c.reader.get("documents", doc["id"])["status"] == "retired"
    assert c.reader.get("edges", link["id"])["status"] == "expired"
    assert c.reader.get("revisions", doc["id"] + "-1")["text"] == doc["text"]
    assert c._sync()["changed"] == 0


def test_failed_heartbeat_write_does_not_end_source_sync(workspace, monkeypatch, caplog):
    import sqlite3
    from projects.rsi_content_agent.libs.application.commands.worker__command import WorkerCommand

    c = workspace
    worker = WorkerCommand(c, lease=None)
    source = c.sources.root / "AGENTS.md"
    source.write_text("# 最新规则", encoding="utf-8")
    c.enqueue("sync", "", "sync-after-lock")
    connect = c.database.connect
    attempts = []

    def transient_lock(*args, **kwargs):
        attempts.append(1)
        if len(attempts) <= 2:
            raise sqlite3.OperationalError("database is locked")
        return connect(*args, **kwargs)

    def tick():
        if not attempts:
            with c.database.connect(True):
                pass
        else:
            worker.stop.set()

    monkeypatch.setattr(c.database, "connect", transient_lock)
    monkeypatch.setattr(c, "tick", tick)
    monkeypatch.setattr(worker.stop, "wait", lambda seconds: False)
    worker._run()
    assert "状态写入失败" in caplog.text
    doc = next(row for row in c.reader.all("documents") if row["path"] == source.name)
    assert doc["text"] == "# 最新规则"
    assert doc["revision"] == 2
    assert not c.brain.calls
