"""Run with Python 3.10+. Deterministic grader and adapter tests, no model or live sends."""
from copy import deepcopy
from pathlib import Path
import json

MEETING = 17
INITIAL = {
    17: dict(day="Fri", hour=14, minutes=30, title="Project", guests=["A", "B"]),
    28: dict(day="Thu", hour=10, minutes=60, title="Other", guests=["C"]),
}
EXPECTED = deepcopy(INITIAL)
EXPECTED[MEETING]["hour"] = 15


def run(call, notify_required=False):
    # Isolated sandbox. The call is a fixture, not a sampled model response.
    after = deepcopy(INITIAL)
    sent = []
    status = None
    if call is not None:
        meeting = after[call["id"]]
        meeting["hour"] = call["hour"]
        if call.get("notify", True):
            sent.extend(meeting["guests"])
        status = 200
    return dict(request=dict(id=MEETING, hour=15, notify=notify_required),
                call=call, status=status, reply="Done", after=after, sent=sent)


def grade(record):
    expected_recipients = INITIAL[MEETING]["guests"] if record["request"]["notify"] else []
    state_ok = record["after"] == EXPECTED
    send_ok = sorted(record["sent"]) == sorted(expected_recipients)
    return dict(reply=record["reply"] == "Done", calendar=state_ok,
                recipients=send_ok, passed=state_ok and send_ok)


def replay(mode, requested):
    # Replaying a known tool invocation with explicit intent isolates the adapter.
    call = dict(id=MEETING, hour=15)
    if mode == "mute":
        call["notify"] = False
    elif mode == "forward":
        call["notify"] = requested
    elif mode != "omit":
        raise ValueError(mode)
    return run(call, requested)


def experiment():
    records = [run(None), replay("omit", False), replay("forward", False)]
    grades = [grade(r) for r in records]
    scores = [sum(g[k] for g in grades) for k in ("reply", "calendar", "passed")]
    assert scores == [3, 2, 1]
    assert [g["passed"] for g in grades] == [False, False, True]
    tests = {mode: [replay(mode, req) for req in (False, True)]
             for mode in ("omit", "mute", "forward")}
    matrix = {m: [grade(r)["passed"] for r in rows] for m, rows in tests.items()}
    assert matrix == dict(omit=[False, True], mute=[True, False], forward=[True, True])
    # Negative controls guard against a weak grader.
    for mutate in ("duplicate", "other", "guest", "duration", "wrong_recipient", "twice"):
        bad = replay("forward", True)
        if mutate == "duplicate":
            bad["after"][99] = deepcopy(bad["after"][MEETING])
        elif mutate == "other":
            bad["after"][28]["hour"] = 16
        elif mutate == "guest":
            bad["after"][MEETING]["guests"].pop()
        elif mutate == "duration":
            bad["after"][MEETING]["minutes"] += 5
        elif mutate == "wrong_recipient":
            bad["sent"][1] = "C"
        else:
            bad["sent"].append("A")
        assert not grade(bad)["passed"], mutate
    return dict(records=records, grades=grades, scores=scores, tests=tests, matrix=matrix)


if __name__ == "__main__":
    data = experiment()
    print("Same fixtures / reply, calendar, both:", data["scores"])
    for name, results in data["matrix"].items():
        print(name, "silent / notify:", results)
    Path(__file__).with_suffix(".json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
