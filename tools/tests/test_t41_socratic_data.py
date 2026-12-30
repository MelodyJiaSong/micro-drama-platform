import importlib.util
from pathlib import Path


MODULE_PATH = (
    Path(__file__).resolve().parents[2]
    / "ai_videos/edu_videos/ai_terms/t41_llm_as_a_judge/scenes/data.py"
)
SPEC = importlib.util.spec_from_file_location("t41_socratic_data", MODULE_PATH)
DATA = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DATA)


def row(index, g1, g2):
    return {
        "question_id": index,
        "model_1": "M1",
        "model_2": "M2",
        "judge": ["gpt-4", "pair-v2"],
        "turn": 1,
        "g1_winner": g1,
        "g2_winner": g2,
    }


def test_complete_pair_metrics_use_matching_denominators():
    rows = [
        row(1, "model_1", "model_1"),
        row(2, "model_2", "model_2"),
        row(3, "model_1", "model_2"),
        row(4, "tie", "model_1"),
        row(5, "model_1", "error"),
        row(6, "tie", "tie"),
    ]

    result = DATA.audit_scope(rows)

    assert result["complete_pairs"] == 5
    assert result["conflicts"] == 2
    assert result["conflict_rate"] == 2 / 5
    position = result["position_complete_pairs"]
    assert position["first_wins"] == 4
    assert position["judgments"] == 7
    assert position["first_rate"] == 4 / 7


def test_position_metrics_can_be_reconciled_with_single_judgment_scope():
    rows = [row(1, "model_1", "error")]

    result = DATA.audit_scope(rows)

    assert result["position_complete_pairs"]["judgments"] == 0
    assert result["position_all_valid_judgments"]["first_wins"] == 1
    assert result["position_all_valid_judgments"]["judgments"] == 1


def test_answer_block_swap_validation():
    prompt_a = (
        "[User Question]\nQ\n"
        "[The Start of Assistant A's Answer]\nalpha\n[The End of Assistant A's Answer]\n"
        "[The Start of Assistant B's Answer]\nbeta\n[The End of Assistant B's Answer]"
    )
    prompt_b = (
        "[User Question]\nQ\n"
        "[The Start of Assistant A's Answer]\nbeta\n[The End of Assistant A's Answer]\n"
        "[The Start of Assistant B's Answer]\nalpha\n[The End of Assistant B's Answer]"
    )
    example = row(1, "model_1", "model_2")
    example["g1_user_prompt"] = prompt_a
    example["g2_user_prompt"] = prompt_b
    example["g1_judgment"] = "[[A]]"
    example["g2_judgment"] = "[[A]]"

    result = DATA.audit_scope([example])

    assert result["swap_validation"] == {"ok": 1, "failed": 0}
    assert result["conflicts"] == 1
    assert result["position_complete_pairs"]["first_wins"] == 2
