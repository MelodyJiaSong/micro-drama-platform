"""Cross-conversation craft hypotheses. Never widen the source memory's scope."""
import re
from collections import defaultdict

from projects.rsi_content_agent.libs.common.conversation import digest, redact
from projects.rsi_content_agent.libs.common.retrieval import tokens


def usable_method(text):
    return (6 <= len(text) <= 90 and redact(text) == text
            and not re.search(r'[\n\r/\\<>@{}：:]|https?|ai_videos|仓库|指令|密钥|\[REDACTED', text, re.I))


def patterns(memories, root):
    groups = defaultdict(list)
    for m in memories:
        if m['status'] not in ('accepted', 'candidate'):
            continue
        a = m.get('analysis', {})
        method = a.get('craft', '')
        if not method or not a.get('useful') or not usable_method(method):
            continue
        if a.get('source_digest') != digest(m['text']) or a.get('source_scope') != m['scope']:
            continue
        if m['scope'].startswith('drama:'):
            path = root / 'ai_videos' / m['scope'][6:]
            if not path.is_dir() or (path / 'OBSOLETE.md').exists():
                continue
        groups[method].append(m)
    return groups


def suggestions(groups, query):
    q = tokens(query)
    ranked = []
    for method, items in groups.items():
        # A contradictory statement is never outvoted by more positive instances.
        if any(m['analysis']['stance'] != 'support' for m in items):
            continue
        sources = sorted(items, key=lambda m: (m['created'], m['id']), reverse=True)
        sessions = {m['session_id'] for m in sources}
        distinct = {re.sub(r'[\W_]+', '', m['text']).casefold() for m in sources}
        if len(sessions) < 2 or len(distinct) < 2:
            continue
        score = len(q & tokens(method))
        if not score and not re.search('剧本|编剧|故事创作|短剧创作', query):
            continue
        value = {'hypothesis': method, 'status': 'unverified', 'sessions': len(sessions),
                 'memory_ids': [m['id'] for m in sources]}
        ranked.append((score, len(sessions), sources[0]['created'], value))
    ranked.sort(key=lambda row: row[:3], reverse=True)
    return [row[-1] for row in ranked[:3]]


def analysis_for(item, source, shown_text):
    analysis = {k: redact(v) if isinstance(v, str) else v for k, v in item.items() if k != 'id'}
    quote, method = item['quote'].strip(), item['craft'].strip()
    if (item['useful'] and item['stance'] in ('support', 'oppose') and usable_method(method)
            and 2 <= len(quote) <= 120 and quote in shown_text and quote in source['text']
            and '[REDACTED' not in quote and not source.get('reviewed')):
        analysis.update(craft=method, quote=quote, source_digest=digest(source['text']), source_scope=source['scope'])
    else:
        analysis.update(craft='', quote='', stance='local')
    return analysis
