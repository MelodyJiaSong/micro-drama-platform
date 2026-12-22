"""Run the SQL, replay one blinded review and test the grader without network calls."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3

EVIDENCE = Path(__file__).resolve().parents[1] / "_internal/reviews/engineering"
ROWS = [("Lin", "09:00"), ("Lin", "14:00"), ("Zhou", "16:00")]
QUERIES = ["SELECT COUNT(*) FROM logins", "SELECT COUNT(DISTINCT user_id) FROM logins"]


def check_reply(reply, comment):
    """Validate provenance and structure only. A well-formed verdict can still be wrong."""
    if not isinstance(reply, dict) or set(reply) != {"verdict", "quote", "reason"}:
        return "INVALID"
    verdict, quote, reason = (reply[k] for k in ("verdict", "quote", "reason"))
    if verdict not in ("PASS", "FAIL", "ABSTAIN") or not isinstance(reason, str) or not reason.strip():
        return "INVALID"
    if quote is None:
        return verdict if verdict == "ABSTAIN" else "INVALID"
    if not isinstance(quote, str) or not quote.strip() or quote not in comment:
        return "INVALID"
    return verdict


def audit(labels, decisions):
    counts = Counter(zip(labels, decisions, strict=True))
    if any(a not in ("PASS", "FAIL") or b not in ("PASS", "FAIL", "ABSTAIN", "INVALID")
           for a, b in counts):
        raise ValueError("Unrecognized label or decision")
    good, bad = (sum(v for (a, _), v in counts.items() if a == k) for k in ("PASS", "FAIL"))
    return dict(good=good, bad=bad, agreed=counts["PASS", "PASS"] + counts["FAIL", "FAIL"],
                false_pass=counts["FAIL", "PASS"], false_fail=counts["PASS", "FAIL"],
                abstained=counts["PASS", "ABSTAIN"] + counts["FAIL", "ABSTAIN"],
                invalid=counts["PASS", "INVALID"] + counts["FAIL", "INVALID"])


def replay():
    source = (EVIDENCE / "judge_input.txt").read_text(encoding="utf8")
    cases = [line.split(" | ") for line in source.splitlines() if " | " in line]
    output = (EVIDENCE / "judge_output.md").read_text(encoding="utf8").split("---", 2)[-1]
    answers = json.loads(output)
    results = []
    for (key, goal, comment), item in zip(cases, answers, strict=True):
        reply = {k: v for k, v in item.items() if k != "id"}
        assert item["id"] == key and check_reply(reply, comment) in ("PASS", "FAIL")
        results.append({"id": key, "criterion": goal, "comment": comment, **reply})
    assert [row["verdict"] for row in results] == ["FAIL", "PASS", "PASS", "FAIL", "FAIL", "FAIL"]
    assert results[0]["comment"] == results[2]["comment"]
    assert results[1]["comment"] == results[5]["comment"]
    return results


def experiment():
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE logins(user_id TEXT NOT NULL, login_time TEXT NOT NULL)")
        db.executemany("INSERT INTO logins VALUES (?, ?)", ROWS)
        counts = [db.execute(sql).fetchone()[0] for sql in QUERIES]
    assert counts == [3, 2]
    reviews = replay()
    comment = reviews[0]["comment"]
    invented = {"verdict": "PASS", "quote": "测试返回 3，预期 2", "reason": "有数字"}
    assert check_reply(invented, comment) == "INVALID"
    assert check_reply({"verdict": "ABSTAIN", "quote": None, "reason": "未提供需求"}, comment) == "ABSTAIN"
    assert check_reply({"verdict": "PASS", "quote": comment, "reason": "改法对"}, comment) == "PASS"
    assert check_reply({"verdict": "PASS"}, comment) == "INVALID"
    labels = ["PASS"] * 90 + ["FAIL"] * 10
    baseline = audit(labels, ["PASS"] * len(labels))
    assert baseline == dict(good=90, bad=10, agreed=90, false_pass=10, false_fail=0, abstained=0, invalid=0)
    abstaining = audit(labels, ["ABSTAIN"] * len(labels))
    assert abstaining["false_pass"] == abstaining["false_fail"] == 0
    assert abstaining["abstained"] == len(labels)
    check = audit(["PASS", "FAIL", "PASS", "FAIL"], ["INVALID", "ABSTAIN", "FAIL", "PASS"])
    assert [check[k] for k in ("invalid", "abstained", "false_fail", "false_pass")] == [1] * 4
    return dict(events=ROWS, queries=QUERIES, counts=counts, expected=2, reviews=reviews, always_pass=baseline, always_abstain=abstaining)


if __name__ == "__main__":
    result = experiment()
    Path(__file__).with_suffix(".json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print("SQLite:", result["counts"])
    for row in result["reviews"]:
        print(row["id"], row["criterion"], row["verdict"], row["quote"])
    print("Synthetic always-pass baseline:", result["always_pass"])
