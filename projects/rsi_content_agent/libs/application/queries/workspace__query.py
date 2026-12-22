import os
from datetime import datetime, timezone
from projects.rsi_content_agent.libs.application.dtos.workspace__dto import WorkspaceQdto
from projects.rsi_content_agent.libs.common.retrieval import retrieve
from projects.rsi_content_agent.libs.common.benchmark import CASES

class WorkspaceQuery:
    def __init__(self, reader, sources, brain):
        self.reader, self.sources, self.brain = reader, sources, brain

    def snapshot(self) -> WorkspaceQdto:
        with self.reader.database.connect() as db:
            keys = ('documents', 'edges', 'runs', 'decisions', 'experiments', 'versions', 'schedules', 'feedback', 'settings', 'runtime', 'usage')
            data = {kind: self.reader.all(kind, db) for kind in keys}
            data['revisions'] = [{k: v for k, v in row.items() if k != 'text'} for row in self.reader.all('revisions', db)]
        data['events'] = self.reader.events()
        data['host'] = self.reader.host()
        data['server_time'] = datetime.now(timezone.utc).isoformat()
        data['model_available'] = self.brain.available()
        data['benchmark'] = [{'split': split, 'question': question, 'expected': expected} for split, question, expected in CASES]
        data['limitations'] = ['自动晋升只覆盖检索策略；尚不代表编剧或成片质量提高', '未接入向量检索、权重训练、成片生成和发布', '本机关闭或休眠时任务不会执行；错过的周期合并为一次', '决策展示依据、选项与结论，不采集模型隐式思维链']
        return WorkspaceQdto(data)

    def audit(self, before: int | None) -> WorkspaceQdto:
        return WorkspaceQdto({'events': self.reader.events(250, before)})

    def requests(self, offset: int) -> WorkspaceQdto:
        return WorkspaceQdto(self.sources.request_audit(offset, 50000))

    def search(self, query: str) -> WorkspaceQdto:
        docs, edges = self.reader.all('documents'), self.reader.all('edges')
        strategy = next(v['strategy'] for v in self.reader.all('versions') if v['active'])
        return WorkspaceQdto({'matches': retrieve(query, docs, edges, strategy)})

    def revision(self, revision_id: str) -> WorkspaceQdto:
        value = self.reader.get('revisions', revision_id)
        if value is None:
            raise ValueError('未找到知识版本')
        return WorkspaceQdto(value)

