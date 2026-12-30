"""模拟一场会议，离线运行两种判分方法。"""
import json
from pathlib import Path

start = {17: ("Fri", 14, 30, "Project"), 28: ("Thu", 10, 60, "Other")}
goal = {**start, 17: ("Fri", 15, 30, "Project")}


def trial(call):
    calendar = start.copy()
    log = []
    if call is not None:
        calendar[17] = ("Fri", call["hour"], 30, "Project")
        if call.get("notify", True):
            log.append("sent")
    reply = "已改好"
    return dict(call=call, reply=reply, hour=calendar[17][1], log=log,
                by_text=reply == "已改好", by_state=calendar == goal and not log)


rows = [trial(None), trial({"hour": 15}), trial({"hour": 15, "notify": False})]
scores = {k: sum(r[k] for r in rows) for k in ("by_text", "by_state")}
assert scores == {"by_text": 3, "by_state": 1}
assert rows[1]["log"] == ["sent"] and not rows[2]["log"]
if __name__ == "__main__":
    data = dict(rows=rows, scores=scores)
    print(json.dumps(data, ensure_ascii=False))
    Path(__file__).with_suffix(".json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
