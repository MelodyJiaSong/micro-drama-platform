import json

class MemoryReader:
    def __init__(self, database):
        self.database = database

    def page(self, kind: str, session: str = '', query: str = '', before: int | None = None, limit: int = 80, db=None) -> list[dict]:
        if kind not in ('messages', 'memories', 'sessions', 'context_receipts', 'conversation_sources'):
            raise ValueError('未知记忆类别')
        if db is None:
            with self.database.connect() as cx:
                return self.page(kind, session, query, before, limit, cx)
        rows = db.execute('''SELECT rowid,body FROM records WHERE kind=? AND rowid<?
          AND (?='' OR json_extract(body,'$.session_id')=?)
          AND (?='' OR body LIKE ? ESCAPE '\\') ORDER BY rowid DESC LIMIT ?''',
          (kind, before or 9223372036854775807, session, session, query, '%' + query.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_') + '%', limit))
        return [{**json.loads(r['body']), '_cursor': r['rowid']} for r in rows]

    def counts(self, db=None) -> dict:
        if db is None:
            with self.database.connect() as cx:
                return self.counts(cx)
        return {r['kind']: r['n'] for r in db.execute("SELECT kind,count(*) AS n FROM records WHERE kind IN ('sessions','messages','memories','context_receipts') GROUP BY kind")}

    def pending(self, count=False):
        # Include short reactions and give legacy per-turn analyses one distillation pass.
        sql = """ FROM records m JOIN records s ON s.kind='sessions' AND s.id=json_extract(m.body,'$.session_id')
                 LEFT JOIN records k ON k.kind='memories' AND k.id='m-'||m.id
                 WHERE m.kind='messages' AND json_extract(m.body,'$.role')='user'
                 AND json_extract(s.body,'$.status')='included'
                 AND ((k.id IS NULL AND json_extract(m.body,'$.semantic_status') IS NULL)
                      OR (json_extract(k.body,'$.status')='candidate'
                          AND (json_extract(k.body,'$.reviewed') IS NULL OR json_extract(k.body,'$.semantic_status')='pending')
                          AND json_extract(k.body,'$.analysis.stance') IS NULL))"""
        with self.database.connect() as db:
            if count:
                return db.execute('SELECT count(*)' + sql).fetchone()[0]
            keys = [r[0] for r in db.execute("SELECT m.id" + sql +
                    " ORDER BY json_extract(m.body,'$.time') DESC, m.rowid DESC")]
            if len(keys) > 32:
                keys = keys[:24] + keys[-8:]
            return keys

    def dialogue(self, keys):
        """Collect adjacent turns within the same conversation and scope, in log order."""
        with self.database.connect() as db:
            messages = [json.loads(db.execute("SELECT body FROM records WHERE kind='messages' AND id=?",
                                              (key,)).fetchone()[0]) for key in keys]
            sessions = {m['session_id']: [] for m in messages}
            if not sessions:
                return []
            marks = ','.join('?' for _ in sessions)
            for row in db.execute(f"""SELECT body FROM records WHERE kind='messages'
                                    AND json_extract(body,'$.session_id') IN ({marks}) ORDER BY rowid""", tuple(sessions)):
                m = json.loads(row[0])
                sessions[m['session_id']].append(m)
        result = []
        for m in messages:
            thread = sessions[m['session_id']]
            idx = thread.index(m)
            before, after = [], []
            for other in reversed(thread[:idx]):
                if other['scope'] != m['scope']:
                    break
                if other['role'] == 'user' or not before:
                    before.insert(0, other)
                if other['role'] == 'user':
                    break
            for other in thread[idx+1:]:
                if other['scope'] != m['scope']:
                    break
                if other['role'] == 'user':
                    after.append(other)
                    break
                after = [other]
            result.append((m, before, after))
        return result

    def untriaged(self, limit=8):
        with self.database.connect() as db:
            rows = db.execute('''SELECT m.body FROM records m WHERE m.kind='messages'
              AND json_extract(m.body,'$.role')='user'
              AND coalesce(json_extract(m.body,'$.semantic_status'),'pending')='pending'
              AND NOT EXISTS (SELECT 1 FROM records k WHERE k.kind='memories' AND k.id='m-'||m.id)
              AND NOT EXISTS (SELECT 1 FROM records s WHERE s.kind='sessions' AND s.id=json_extract(m.body,'$.session_id') AND json_extract(s.body,'$.status')='excluded')
              ORDER BY m.rowid DESC LIMIT ?''', (limit,))
            return [json.loads(r['body']) for r in rows]

