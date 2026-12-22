import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from character_dialogue import CharacterDialogueReview


class CharacterDialogueGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.topic = Path(self.tmp.name)
        (self.topic / "script.md").write_text("## s1\n- l01: [凯] 怎么看？\n- l02: [林] 看这里。\n", encoding="utf-8")
        (self.topic / "script.en.md").write_text("## s1\n- l01: [Kai] How?\n- l02: [Lin] Look here.\n", encoding="utf-8")
        gate = CharacterDialogueReview(self.topic)
        self.index = {"main_runtime": "kimi", "input_sha256": gate.fingerprints(), "roles": []}
        for role, line in [("凯", "l01"), ("林", "l02")]:
            report = {"worker_id": role, "character": role, "status": "complete", "runtime": "kimi", "independent": True,
                      "input_sha256": gate.fingerprints(), "rows": [{"id": line, "heard_or_seen": "我听见对方的问题", "intent": "我想回答他",
                      "natural_zh": "我的说法", "natural_en": "My words", "reason": "当下问题的回应", "verdict": "pass"}]}
            name = role + ".json"
            (self.topic / name).write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
            self.index["roles"].append({"character": role, "report": name, "sha256": gate.sha(self.topic / name)})
        self.write_index()

    def write_index(self):
        (self.topic / "dialogue_review.json").write_text(json.dumps(self.index, ensure_ascii=False), encoding="utf-8")

    def alter_report(self, at, mutation):
        entry = self.index["roles"][at]
        path = self.topic / entry["report"]
        report = json.loads(path.read_text(encoding="utf-8"))
        mutation(report)
        path.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
        entry["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.write_index()

    def test_complete_then_changed_script_is_stale(self):
        self.assertEqual(CharacterDialogueReview(self.topic).check(), [])
        with (self.topic / "script.en.md").open("a", encoding="utf-8") as f:
            f.write("- l03: [Kai] Again?\n")
        self.assertTrue(any("指纹" in e for e in CharacterDialogueReview(self.topic).check()))

    def test_missing_role_line_and_language_each_block(self):
        self.alter_report(0, lambda r: r["rows"].clear())
        self.assertTrue(any("逐句覆盖" in e for e in CharacterDialogueReview(self.topic).check()))
        self.alter_report(1, lambda r: r["rows"][0].pop("natural_en"))
        self.assertTrue(any("说出口记录" in e for e in CharacterDialogueReview(self.topic).check()))
        self.index["roles"].pop()
        self.write_index()
        self.assertTrue(any("所有说话人" in e for e in CharacterDialogueReview(self.topic).check()))

    def test_same_worker_cannot_cover_two_roles(self):
        self.alter_report(1, lambda r: r.update(worker_id="凯"))
        self.assertTrue(any("多个角色" in e for e in CharacterDialogueReview(self.topic).check()))

    def test_manifest_must_match_reviewed_dialogue(self):
        manifest = {"lang": "en", "scenes": [{"shots": [{"lines": [{"id": "l01", "text": "Old text"}]}]}]}
        self.assertTrue(any("清单" in e for e in CharacterDialogueReview(self.topic).check(manifest)))

    def test_author_and_runtime_exceptions_need_user_evidence(self):
        self.alter_report(0, lambda r: r.update(runtime="codex", independent=False))
        errors = CharacterDialogueReview(self.topic).check()
        self.assertTrue(any("原话" in e for e in errors))
        self.index["authorization"] = {"primary_character": "凯", "primary_role_quote": "你代入凯", "runtime_override_quote": "Codex接手"}
        self.write_index()
        self.assertEqual(CharacterDialogueReview(self.topic).check(), [])

    def test_single_narrator_is_not_forced_into_role_review(self):
        for name in ["script.md", "script.en.md"]:
            (self.topic / name).write_text("## s1\n- l01: Hello.\n", encoding="utf-8")
        self.assertFalse(CharacterDialogueReview(self.topic).required)
        self.assertEqual(CharacterDialogueReview(self.topic).check(), [])

    def test_review_v2_requires_a_separate_spoken_reviewer_and_reason(self):
        self.index["review_version"] = 2
        self.write_index()
        self.assertTrue(any("即兴者" in e for e in CharacterDialogueReview(self.topic).check()))
        for at, role in enumerate(("凯", "林")):
            def upgrade(report, role=role):
                report.update(worker_id=role + "-reviewer", improv_worker_id=role + "-improv",
                              review_materials=["script.md", "script.en.md"], rewrite_first=True)
                report["rows"][0]["spoken_reason"] = "短句直接回应当场观察，没有书面连接词堆叠"
            self.alter_report(at, upgrade)
        self.assertEqual(CharacterDialogueReview(self.topic).check(), [])
        self.alter_report(0, lambda r: r.update(improv_worker_id=r["worker_id"]))
        self.assertTrue(any("即兴者" in e for e in CharacterDialogueReview(self.topic).check()))

    def test_review_v2_rejects_intent_only_evidence(self):
        self.index["review_version"] = 2
        self.write_index()
        for at, role in enumerate(("凯", "林")):
            self.alter_report(at, lambda r: r.update(improv_worker_id=role + "-improv", worker_id=role + "-reviewer",
                                                      review_materials=["script.md", "script.en.md"], rewrite_first=True))
        self.assertTrue(any("独立口语" in e for e in CharacterDialogueReview(self.topic).check()))
        self.alter_report(0, lambda r: r["rows"][0].update(spoken_reason=""))
        self.assertTrue(any("独立口语" in e for e in CharacterDialogueReview(self.topic).check()))

    def test_audio_entrypoints_stop_before_synthesis_without_role_review(self):
        import audio_preview
        import edu_video
        (self.topic / "dialogue_review.json").unlink()
        manifest = self.topic / "manifest.json"
        manifest.write_text(json.dumps({"path": self.topic.name, "lang": "zh"}), encoding="utf-8")
        with patch.object(audio_preview, "REPO", self.topic.parent), patch.object(audio_preview, "synthesize") as synth:
            with self.assertRaisesRegex(SystemExit, "缺逐角色"):
                audio_preview.build(manifest, "zh", False)
            synth.assert_not_called()
        with patch.object(edu_video, "voice_config") as voice:
            with self.assertRaisesRegex(SystemExit, "缺逐角色"):
                edu_video.cmd_tts(SimpleNamespace(dir=self.topic), [])
            voice.assert_not_called()


if __name__ == "__main__":
    unittest.main()
