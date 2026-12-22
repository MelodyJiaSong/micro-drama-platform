from dataclasses import dataclass
import math

@dataclass(frozen=True)
class AgentEntity:
    """Operational invariants, not a predefined creative workflow."""
    daily_calls: int = 3

    def validate_task(self, kind: str, prompt: str) -> None:
        if kind not in {'sync', 'think', 'evolve', 'collect', 'learn', 'explore'}:
            raise ValueError('未知任务类型')
        if kind == 'think' and not prompt.strip():
            raise ValueError('请填写目标')
        if len(prompt) > 12000:
            raise ValueError('目标最多 12000 字')

    def validate_strategy(self, value: dict) -> dict:
        if set(value) != {'title_weight', 'graph_weight', 'max_evidence'}:
            raise ValueError('候选只能修改可评测的检索参数')
        title, graph, limit = value['title_weight'], value['graph_weight'], value['max_evidence']
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) for x in (title, graph, limit)):
            raise ValueError('策略参数必须是有限数值')
        if not 0 <= title <= 5 or not 0 <= graph <= 3 or not 3 <= limit <= 12 or int(limit) != limit:
            raise ValueError('候选参数超出实验范围')
        return {'title_weight': float(title), 'graph_weight': float(graph), 'max_evidence': int(limit)}

    def promotion_reason(self, baseline: dict, candidate: dict, unchanged: bool) -> tuple[bool, str]:
        if not unchanged:
            return False, '评测期间证据源变化，结果失效'
        if candidate['dev'] < baseline['dev'] + .02:
            return False, '开发集增益不足 0.02；保留现行版本'
        if candidate['holdout'] < baseline['holdout'] or any(c < b for b, c in zip(baseline['holdout_rows'], candidate['holdout_rows'])):
            return False, '留出集存在退化；保留现行版本'
        return True, '开发集增益达标且留出集逐例不退化；只晋升检索参数'

