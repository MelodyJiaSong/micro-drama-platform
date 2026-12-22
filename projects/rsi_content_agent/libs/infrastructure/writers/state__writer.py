import hashlib
import json
from datetime import datetime, timezone

class StateWriter:
    def __init__(self, database):
        self.database = database

    def put(self, kind: str, value: dict, db) -> None:
        db.execute('INSERT INTO records(kind,id,body) VALUES (?,?,?) ON CONFLICT(kind,id) DO UPDATE SET body=excluded.body',
                   (kind, value['id'], json.dumps(value, ensure_ascii=False)))

    def event(self, kind: str, value: dict, db) -> None:
        previous = db.execute('SELECT hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        previous = previous['hash'] if previous else '0' * 64
        stamp = datetime.now(timezone.utc).isoformat()
        body = json.dumps(value, ensure_ascii=False, sort_keys=True)
        digest = hashlib.sha256((previous + stamp + kind + body).encode()).hexdigest()
        db.execute('INSERT INTO events(time,type,body,previous,hash) VALUES (?,?,?,?,?)', (stamp, kind, body, previous, digest))

