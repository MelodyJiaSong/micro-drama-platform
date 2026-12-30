from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import urllib.request
from pathlib import Path
from typing import Any, Iterable

URL = (
    "https://huggingface.co/spaces/lmsys/mt-bench/resolve/main/"
    "data/mt_bench/model_judgment/gpt-4_pair.jsonl"
)
ROOT = Path(__file__).resolve().parents[5]
EPISODE = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / ".cache" / "llm_judge_socratic" / "gpt-4_pair.jsonl"
DEFAULT_OUTPUT = EPISODE / "_internal" / "socratic_from_scratch" / "experiment.json"
DEFAULT_WEB_OUTPUT = EPISODE / "scenes" / "data.json"
SCOPE_JUDGE = ["gpt-4", "pair-v2"]
SCOPE_TURN = 1
VALID_WINNERS = {"model_1", "model_2", "tie"}
ANSWER_PATTERN = re.compile(
    r"\[The Start of Assistant A's Answer\]\n(.*?)\n"
    r"\[The End of Assistant A's Answer\].*?"
    r"\[The Start of Assistant B's Answer\]\n(.*?)\n"
    r"\[The End of Assistant B's Answer\]",
    re.S,
)


def judge_key(row: dict[str, Any]) -> str:
    return json.dumps(row.get("judge"), ensure_ascii=False)


def in_scope(row: dict[str, Any]) -> bool:
    return row.get("judge") == SCOPE_JUDGE and row.get("turn") == SCOPE_TURN


def answer_blocks(prompt: str) -> tuple[str, str] | None:
    match = ANSWER_PATTERN.search(prompt)
    return match.groups() if match else None


def question_text(row: dict[str, Any]) -> str:
    return row.get("g1_user_prompt", "").split("[The Start of Assistant A's Answer]", 1)[0].strip()


def position_counts(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    counts = collections.Counter()
    ties = 0
    invalid = 0
    for row in rows:
        for game in (1, 2):
            winner = row[f"g{game}_winner"]
            if winner == "tie":
                ties += 1
                continue
            if winner not in {"model_1", "model_2"}:
                invalid += 1
                continue
            first_model = "model_1" if game == 1 else "model_2"
            counts["first" if winner == first_model else "second"] += 1
    total = counts["first"] + counts["second"]
    return {
        "first_wins": counts["first"],
        "second_wins": counts["second"],
        "judgments": total,
        "ties": ties,
        "invalid": invalid,
        "first_rate": counts["first"] / total if total else None,
        "second_rate": counts["second"] / total if total else None,
    }


def select_cold_open(scoped: list[dict[str, Any]]) -> dict[str, Any] | None:
    row = next(
        (
            row
            for row in scoped
            if row.get("question_id") == 159
            and row.get("model_1") == "rwkv-4-raven-14b"
            and row.get("model_2") == "gpt-3.5-turbo"
        ),
        None,
    )
    if row is None:
        return None
    g1_answers = answer_blocks(row["g1_user_prompt"])
    g2_answers = answer_blocks(row["g2_user_prompt"])
    return {
        "question_id": row["question_id"],
        "question": question_text(row).removeprefix("[User Question]").strip(),
        "answer_identities": {"answer_1": row["model_1"], "answer_2": row["model_2"]},
        "orders": {"g1": ["answer_1", "answer_2"], "g2": ["answer_2", "answer_1"]},
        "winners": {"g1": row["g1_winner"], "g2": row["g2_winner"]},
        "answers": {"g1": g1_answers, "g2": g2_answers},
        "judgments": {"g1": row["g1_judgment"], "g2": row["g2_judgment"]},
    }


def audit_scope(scoped: list[dict[str, Any]]) -> dict[str, Any]:
    complete = [
        row
        for row in scoped
        if all(row.get(f"g{game}_winner") in VALID_WINNERS for game in (1, 2))
    ]
    conflicts = [row for row in complete if row["g1_winner"] != row["g2_winner"]]
    first_position_both = [
        row
        for row in complete
        if row["g1_winner"] == "model_1" and row["g2_winner"] == "model_2"
    ]
    second_position_both = [
        row
        for row in complete
        if row["g1_winner"] == "model_2" and row["g2_winner"] == "model_1"
    ]
    swap_ok = 0
    swap_failed = 0
    for row in scoped:
        g1 = answer_blocks(row.get("g1_user_prompt", ""))
        g2 = answer_blocks(row.get("g2_user_prompt", ""))
        if g1 is None or g2 is None:
            swap_failed += 1
        elif g1[0] == g2[1] and g1[1] == g2[0]:
            swap_ok += 1
        else:
            swap_failed += 1
    candidates = []
    for row in first_position_both + second_position_both:
        candidates.append(
            {
                "question_id": row["question_id"],
                "model_1": row["model_1"],
                "model_2": row["model_2"],
                "question": question_text(row),
                "g1_winner": row["g1_winner"],
                "g2_winner": row["g2_winner"],
                "g1_judgment": row.get("g1_judgment", ""),
                "g2_judgment": row.get("g2_judgment", ""),
            }
        )
    errors = {
        f"g{game}": sum(row.get(f"g{game}_winner") == "error" for row in scoped)
        for game in (1, 2)
    }
    return {
        "scope": {"judge": SCOPE_JUDGE, "turn": SCOPE_TURN, "rows": len(scoped)},
        "questions": len({row["question_id"] for row in scoped}),
        "model_pairs": len({(row["model_1"], row["model_2"]) for row in scoped}),
        "errors": errors,
        "complete_pairs": len(complete),
        "excluded_pairs": len(scoped) - len(complete),
        "conflicts": len(conflicts),
        "conflict_rate": len(conflicts) / len(complete) if complete else None,
        "position_complete_pairs": position_counts(complete),
        "position_all_valid_judgments": position_counts(scoped),
        "swap_validation": {"ok": swap_ok, "failed": swap_failed},
        "first_position_both": len(first_position_both),
        "second_position_both": len(second_position_both),
        "cold_open_candidates": candidates,
        "cold_open": select_cold_open(scoped),
    }


def analyze(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    groups = collections.Counter()
    scoped = []
    total = 0
    for row in rows:
        total += 1
        groups[(judge_key(row), row.get("turn"))] += 1
        if in_scope(row):
            scoped.append(row)
    result = audit_scope(scoped)
    result["total_rows"] = total
    result["groups"] = [
        {"judge": json.loads(judge), "turn": turn, "rows": count}
        for (judge, turn), count in sorted(groups.items())
    ]
    return result


def download(source: Path) -> str:
    source.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with urllib.request.urlopen(URL, timeout=120) as response, source.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)
            digest.update(chunk)
    return digest.hexdigest()


def file_digest(source: Path) -> str:
    digest = hashlib.sha256()
    with source.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--web-output", type=Path, default=DEFAULT_WEB_OUTPUT)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.download:
        download(args.source)
    if not args.source.exists():
        raise SystemExit(f"Missing source: {args.source}; run with --download")
    with args.source.open("r", encoding="utf-8") as stream:
        result = analyze(json.loads(line) for line in stream if line.strip())
    result["source"] = {"url": URL, "sha256": file_digest(args.source)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    web_result = {key: value for key, value in result.items() if key not in {"cold_open_candidates", "groups"}}
    args.web_output.write_text(json.dumps(web_result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "cold_open_candidates"}, ensure_ascii=False, indent=2))
    print(f"COLD_OPEN_CANDIDATES {len(result['cold_open_candidates'])}")
    print(f"WROTE {args.output}")


if __name__ == "__main__":
    main()
