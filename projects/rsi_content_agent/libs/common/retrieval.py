"""Pure, reproducible Unicode retrieval; no hidden vector service or model calls."""
import re
import math

def tokens(text: str) -> set[str]:
    result = set(re.findall(r'[a-z0-9_]{2,}', text.lower()))
    for run in re.findall(r'[\u4e00-\u9fff]+', text):
        if len(run) == 1:
            result.add(run)
        else:
            result.update(run[i:i+2] for i in range(len(run)-1))
    return result

def retrieve(query: str, docs: list[dict], edges: list[dict], strategy: dict) -> list[dict]:
    live = [d for d in docs if d.get('status') == 'current']
    q = tokens(query)
    freq = {t: sum(t in tokens(d['text']) for d in live) for t in q}
    scores = {}
    for d in live:
        body, title = tokens(d['text']), tokens(d['title'] + ' ' + d['path'])
        scores[d['id']] = sum(math.log(1 + len(live) / (1 + freq[t])) * (1 + strategy['title_weight'] * (t in title)) for t in q & body) / (1 + math.log(1 + len(body)) / 10)
    # Expand only verified explicit document links, never arbitrary similarity edges.
    seed = dict(scores)
    for edge in edges:
        if edge.get('status') == 'current' and edge['target'] in scores and edge['source'] in seed:
            scores[edge['target']] += .15 * strategy['graph_weight'] * seed[edge['source']]
    ranked = sorted(live, key=lambda d: (-scores[d['id']], d['id']))
    return [{**d, 'score': round(scores[d['id']], 5)} for d in ranked if scores[d['id']] > 0][:strategy['max_evidence']]

