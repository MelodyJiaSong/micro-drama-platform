from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256
from typing import Any
import json
import unicodedata

CHINA = timezone(timedelta(hours=8))
CONTROL = "围绕主题直接梳理背景、关键事实与未解决的问题，交代证据边界。"
BASE = "original"
CHOICES = {"a", "b", "both", "neither", "unsure"}


def stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def local_day(utc: str) -> str:
    return datetime.fromisoformat(utc).astimezone(CHINA).date().isoformat()


def fingerprint(value: Any) -> str:
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def normalized(text: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFKC', text).casefold() if c.isalnum())


class LearningEntity:
    @staticmethod
    def context(reader, db, scope: str) -> dict:
        def records(kind):
            return [v for v in reader.all(kind, db) if v['scope'] == scope]

        pairs = records('learning_pairs')
        votes = {v['pair']: v for v in records('preferences') if not v.get('withdrawn')}
        methods = records('hypotheses')
        versions = records('learning_versions')
        active = versions[-1]['method'] if versions else BASE
        for method in methods:
            rows = [p for p in pairs if p['method'] == method['id']]
            trials = [(p, votes[p['id']]) for p in rows if p['id'] in votes]
            support = {normalized(p['goal']) for p, v in trials if v['winner'] == method['id']}
            contrary = [p['id'] for p, v in trials if v['winner'] == method['control'] or v['choice'] == 'neither']
            holdout = any(p['holdout'] and v['winner'] == method['id'] for p, v in trials)
            eligible = len(support) >= 2 and holdout and not contrary and not method.get('retired')
            state = ('retired' if method.get('retired') else 'challenged' if contrary else
                     'adopted' if active == method['id'] and eligible else 'supported' if eligible else
                     'experimenting' if rows else 'hypothesis')
            method.update(state=state, eligible=eligible, topics=len(support), holdout_win=holdout,
                          contrary=contrary, wins=sum(v['winner'] == method['id'] for _, v in trials),
                          choices=len(trials))
        selected = next((m for m in methods if m['state'] == 'adopted'), None)
        return dict(pairs=pairs, votes=votes, methods=methods, versions=versions, active=active,
                    selected=selected, audience=records('audience'), observations=records('learning_observations'))

    @staticmethod
    def visible(ctx: dict) -> dict:
        today = local_day(stamp())
        pending, closed = [], []
        for p in ctx['pairs']:
            vote = ctx['votes'].get(p['id'])
            if vote:
                closed.append({**p, 'vote': vote})
            elif not p.get('void'):
                pending.append({k: p[k] for k in ('id', 'goal', 'a', 'b', 'created', 'holdout')})
        def count(rows):
            return sum(local_day(r['created']) == today for r in rows)
        shown = {p['method'] for p in closed}
        methods = [m for m in ctx['methods'] if m['id'] in shown or m['state'] == 'hypothesis']
        trend = {}
        for item in closed:
            day = local_day(item['vote']['created'])
            row = trend.setdefault(day, {'day':day,'candidate':0,'control':0,'both':0,'neither':0,'unsure':0})
            v = item['vote']
            label = ('candidate' if v['winner'] == item['method'] else 'control') if v['winner'] else v['choice']
            row[label] += 1
        return {'trend':sorted(trend.values(), key=lambda r:r['day'], reverse=True), 'day': today, 'pending': pending, 'closed': closed[::-1], 'methods': methods[::-1],
                'observations': ctx['observations'][::-1], 'versions': ctx['versions'][::-1],
                'active': ctx['active'], 'selected': ctx['selected'], 'audience': ctx['audience'][::-1],
                'today': {'pairs': count(ctx['pairs']), 'votes': count(ctx['votes'].values()),
                          'observations': count(ctx['observations']), 'methods': count(ctx['methods'])}}
