import json

class StateReader:
    def __init__(self, database):
        self.database = database

    def all(self, kind: str, db=None) -> list[dict]:
        if db is None:
            with self.database.connect() as cx:
                return self.all(kind, cx)
        return [json.loads(row['body']) for row in db.execute('SELECT body FROM records WHERE kind=? ORDER BY rowid', (kind,))]

    def get(self, kind: str, key: str, db=None) -> dict | None:
        if db is None:
            with self.database.connect() as cx:
                return self.get(kind, key, cx)
        row = db.execute('SELECT body FROM records WHERE kind=? AND id=?', (kind, key)).fetchone()
        return json.loads(row['body']) if row else None

    def events(self, limit: int = 250, before: int | None = None) -> list[dict]:
        with self.database.connect() as db:
            return [{**dict(row), 'body': json.loads(row['body'])} for row in db.execute('SELECT * FROM events WHERE seq < ? ORDER BY seq DESC LIMIT ?', (before or 9223372036854775807, limit))]

    def host(self) -> dict:
        result = {}
        for name in ('host', 'startup'):
            path = self.database.directory / (name + '.json')
            try:
                result[name] = json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else {'state': 'not_installed'}
            except (OSError, ValueError):
                result[name] = {'state': 'read_unavailable'}
        return result

