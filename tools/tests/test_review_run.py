import hashlib
import json
import os
import shutil
import time
from pathlib import Path

import pytest

from tools import review_run as rr
from tools.internal_archive import InternalArchive


@pytest.mark.single_review
def test_performance_evidence_in_real_pregen_assignments():
    roster = json.loads(rr.ROSTER.read_text(encoding="utf-8"))
    items = rr.build_items("pregen", ["s1"], roster, 1)
    fields = {r["id"]: r for it in items for r in it["rubric"]}
    required = {r["id"] for it in items for r in it["must"]}
    for key, evidence in {"C8": "无台词", "F4": "预演", "K8": "手位", "T7": "实际上传"}.items():
        assert key in required and fields[key]["critical"]
        assert evidence in fields[key]["question"]
    assert "静止时长本身不扣分" in fields["C9"]["question"]


REAL_ROSTER = rr.ROSTER


@pytest.fixture(autouse=True)
def session_runtime(monkeypatch):
    monkeypatch.delenv("CODEX_THREAD_ID", raising=False)
    monkeypatch.delenv("CODEX_SESSION_ID", raising=False)
    monkeypatch.setenv("KIMI_CODE_SESSION_ID", "historical-review-tests")


def make_episode(tmp: Path) -> Path:
    drama = tmp / "demo"; ep = drama / "episodes" / "ep01"
    ep.mkdir(parents=True)
    (drama / "bible.md").write_text("# bible", encoding="utf-8")
    (drama / "README.md").write_text("# Demo Drama\n", encoding="utf-8")
    from tools.tests.test_scene_assets import scene_data
    from tools.asset_registry import CATALOG
    links, assets = {}, []
    pid = "c1_young"
    for n, slot in enumerate(("portrait", "views", "expressions", "card", "voice"), 1):
        key = pid + "_" + slot
        link = dict(id=key, version="young", sha256=str(n) * 64)
        audio = slot == "voice"
        assets.append(dict(**link, subject="c1", category="角色", title="甲", character="甲",
                           path="ai_videos/demo/" + key + (".mp3" if audio else ".png"), slot=slot,
                           status="current", variant="young", kind="audio" if audio else "image",
                           sources=list(links.values()) if slot == "card" else []))
        links[slot] = link
    pack = dict(id=pid, version="young", characterId="c1", character="甲", stage="青年", costume="灰衣",
                **links, angles=["正面", "侧面", "背面"], emotions=["开心", "悲伤", "愤怒"], status="current")
    (drama / CATALOG).parent.mkdir(exist_ok=True)
    (drama / CATALOG).write_text(json.dumps(dict(schemaVersion="drama-assets/v2", drama="demo",
                                                assets=assets, packages=[pack])))
    folder = ep / "_internal/scene_shots"
    folder.mkdir(parents=True)
    scenes, rows = {}, []
    for i in range(1, 6):
        local = "s" + str(i)
        scene = scene_data("ep01", pid, local)
        sheet = folder / scene["sheet"]
        sheet.write_text(json.dumps(dict(id=local, location="街", time="晨", purpose="p",
                                         shots=[dict(id="st1", duration=8)])))
        scene["sha256"] = rr.sha(sheet)
        shot = scene["shots"][0]
        shot["environment"]["plate"]["sha256"] = str(i) * 64
        scenes["ep01_" + local] = scene
        rows.append(dict(id=local, count=1))
    (folder / "index.json").write_text(json.dumps(dict(numbering="local-v1", scenes=rows)))
    (ep / "_internal/scene_assets.json").write_text(json.dumps(dict(
        episode="ep01", drama="demo", numbering="local-v1", assetStandard="drama-assets/v2", scenes=scenes)))
    (ep / "story.json").write_text("{}", encoding="utf-8")
    return ep


def runs(ep: Path) -> list[Path]:
    return sorted(p.parent for p in (ep.parent.parent / "_internal" / "reviews").glob("*/checklist.json"))


def load(run: Path) -> dict:
    return json.loads((run / "checklist.json").read_text(encoding="utf-8"))


HEAD = "| 镜头 | 原条秒数 | 法则·子类 | 严重度 | 本该哪关抓到 | 证据 | 建议改动 |\n|---|---|---|---|---|---|---|\n"
ROWS = HEAD + "| s1_st1 | 1 | 物理 | 重出 | ② | 第3格 | 改（便宜） |\n| s2_st1 | 2 | 物理 | 记录 | ④ | 第4格 | 改 |"


def report(item: dict, clean: bool = False, bad: str = "") -> str:
    """v2 报告：必查项 ✓/✗ ＋ 问题表。"""
    must = "\n".join(f"- {m['id']} {'✗ 有问题' if m['id'] == bad else '✓'}" for m in item["must"])
    body = "结论：无问题\n- 逐镜核过" if clean else ROWS
    return f"## 必查项\n{must}\n\n{body}\n"


def report5(item: dict, scores: dict | None = None, clean: bool = False, rows: str = "", r: bool = False) -> str:
    """v5 报告：评分表（默认每维 3 分＋证据）＋ 问题表 ＋ 整体观察。"""
    scores = scores or {}
    lines = []
    for d in item["rubric"]:
        s = scores.get(d["id"], 3)
        lines.append(f"- {d['id']} {s} " + ("原因：没有首帧可看" if s == 0 else f"证据：s1_st1 第3格逐格核过 {d['name']}"))
    if r:
        lines.append("- R 3 证据：上一轮问题逐条复核，都已改好")
    body = "结论：无问题" if clean else (rows or ROWS)
    return "## 评分表\n" + "\n".join(lines) + f"\n\n{body}\n\n## 整体观察\n- 还行\n"


def item_of(run: Path, iid: str) -> dict:
    return next(x for x in load(run)["items"] if x["id"] == iid)


def tick5(run: Path, tmp: Path, it: dict, slot: str, text: str) -> int:
    p = tmp / f"{run.name}_{it['id']}__{slot}.md"
    p.write_text(text, encoding="utf-8")
    return rr.main(["tick", str(run), it["id"], "--slot", slot, "--report", str(p), "--by", f"{it['slots'][slot]['model']}/{it['id']}__{slot}"])


def tick_all(run: Path, tmp: Path, clean: bool = False, skip: tuple = ()) -> None:
    loop = load(run)["loop"]
    for it in load(run)["items"]:
        if it["id"] in skip:
            continue
        assert tick5(run, tmp, it, "a", report5(it, clean=clean, r=loop > 1)) == 0
        assert item_of(run, it["id"])["status"] == "done"


def test_new_saves_under_the_drama_with_must_checks(tmp_path):
    ep = make_episode(tmp_path)
    assert rr.main(["new", str(ep), "--stage", "filming", "--known", "旧发色"]) == 0
    run, = runs(ep)
    assert run.parent == tmp_path / "demo" / "_internal" / "reviews" and run.name.startswith("ep01_") and run.name.endswith("_filming_r1")
    data = load(run)
    ids = [x["id"] for x in data["items"]]
    assert ids == ["physics_A", "physics_B", "physics_C", "character_A", "character_B", "continuity", "era", "prompt_text", "role_c1"]   # 角色立场：每个出场人物一位（follow-up 063）
    assert data["items"][0]["scope"] == ["ep01_s1", "ep01_s2"] and data["loop"] == 1 and data["state"] == "进行中"
    assert [m["id"] for m in data["items"][0]["must"]][:2] == ["P1", "P2"]
    task = (run / "items/physics_A__a.md").read_text(encoding="utf-8")
    assert "**P1**" in task and "tick" in task
    assert (run / "materials/shots/ep01_s1_st1/spec.md").is_file()
    assert data["version"] == rr.VERSION and "adjudicator" not in data


def test_drama_list_uses_only_internal_review_directory(tmp_path, capsys):
    ep = make_episode(tmp_path)
    assert rr.main(["new", str(ep), "--stage", "filming", "--no-materials"]) == 0
    run, = runs(ep)
    capsys.readouterr()
    assert rr.main(["list", str(ep.parent.parent)]) == 0
    assert run.name in capsys.readouterr().out
    legacy = ep.parent.parent / "reviews" / run.name
    assert rr.resolve(str(legacy)) != run
    assert rr.resolve(str(run)) == run


@pytest.mark.parametrize("runner", ["kimi", "codex"])
def test_each_item_has_one_independent_task_for_the_active_runtime(tmp_path, runner):
    ep = make_episode(tmp_path)
    rr.main(["new", str(ep), "--stage", "filming", "--runner", runner])
    run, = runs(ep)
    assert rr.current_review(load(run))
    it = item_of(run, "physics_A")
    assert list(it["slots"]) == ["a"]
    a = it["slots"]["a"]
    assert (a["runner"], a["model"]) == (runner, runner)
    assert a["report"] == "reports/physics_A__a.md"
    text = (run / a["prompt"]).read_text(encoding="utf-8")
    assert all(x in text for x in ("**P1**", "评分表", "范围", "材料", "审法", "--slot a", f"{runner}/physics_A__a"))
    assert "REPORT WRITTEN" not in text and "--attest-log" not in text
    assert not list((run / "items").glob("*__b.md"))
    assert "## 评分表" in (run / "BRIEF.md").read_text(encoding="utf-8")


def test_tick_requires_reviewer_table_and_every_must(tmp_path):
    """v5 下同样的规矩：报告要有、问题表要有、每维都要写、作者不能代勾；另外要用 --slot 指明哪一位。"""
    ep = make_episode(tmp_path); rr.main(["new", str(ep), "--stage", "filming"]); run, = runs(ep)
    it = item_of(run, "era")
    rep = tmp_path / "era.md"

    def t(by="kimi/era__a", slot="a"):
        return rr.main(["tick", str(run), "era", "--slot", slot, "--report", str(rep), "--by", by])
    with pytest.raises(SystemExit, match="报告不存在"):
        t()
    rep.write_text("看过了，挺好", encoding="utf-8")
    with pytest.raises(SystemExit, match="问题表"):
        t()
    rep.write_text("\n".join(ln for ln in report5(it).splitlines() if not ln.startswith("- E3 ")), encoding="utf-8")
    with pytest.raises(SystemExit, match="E3"):
        t()
    rep.write_text(report5(it, {"E2": 1}), encoding="utf-8")
    with pytest.raises(SystemExit, match="署名"):
        t("codex/era__a")
    for who in ("Kimi Code", "作者", "m/physics_A__a", "m/era", "m/era__b"):
        with pytest.raises(SystemExit, match="作者"):
            t(who)
    with pytest.raises(SystemExit):
        t(slot="b")
    assert t() == 0
    got = item_of(run, "era")
    a = got["slots"]["a"]
    assert a["status"] == "done" and a["rows"] == 2 and a["scores"]["E2"]["score"] == 1 and a["scores"]["E1"]["score"] == 3
    assert got["status"] == "done" and got["ticked_by"] == "kimi/era__a" and got["ticked_by_list"] == ["kimi/era__a"]


def test_gate_needs_every_box_and_failed_blocks(tmp_path):
    ep = make_episode(tmp_path); rr.main(["new", str(ep), "--stage", "filming"]); run, = runs(ep)
    assert rr.main(["gate", str(run)]) == 1
    with pytest.raises(SystemExit):
        rr.main(["fail", str(run), "era", "--slot", "b", "--note", "bad slot"])
    rr.main(["fail", str(run), "era", "--note", "网络 403"])
    era = item_of(run, "era")
    assert era["status"] == "failed" and era["slots"]["a"]["status"] == "failed"
    assert rr.main(["gate", str(run)]) == 1
    tick_all(run, tmp_path)
    assert "note" not in item_of(run, "era")["slots"]["a"]
    assert rr.main(["gate", str(run)]) == 0


def test_loop_needs_changes_rechecks_previous_and_stops_at_two(tmp_path):
    ep = make_episode(tmp_path); rr.main(["new", str(ep), "--stage", "pregen"]); r1, = runs(ep)
    with pytest.raises(SystemExit, match="还没审完"):
        rr.main(["new", str(ep), "--after", str(r1), "--changes", "x"])
    tick_all(r1, tmp_path, clean=True)
    with pytest.raises(SystemExit, match="--changes"):
        rr.main(["new", str(ep), "--after", str(r1)])
    assert rr.main(["new", str(ep), "--after", str(r1), "--changes", "改了 s1_st1 的分镜"]) == 0
    r2 = runs(ep)[-1]; d2 = load(r2)
    assert d2["loop"] == 2 and d2["chain"] == load(r1)["id"] and d2["stage"] == "pregen"
    assert d2["items"][0]["must"][-1]["id"] == "R" and "改了 s1_st1 的分镜" in (r2 / "changes.md").read_text(encoding="utf-8")
    assert "**R**" in (r2 / "items/physics_A__a.md").read_text(encoding="utf-8")
    assert load(r1)["child"].endswith(r2.name)
    era = item_of(r2, "era")
    with pytest.raises(SystemExit, match="previous.md"):
        tick5(r2, tmp_path, era, "a", report5(era, clean=True))           # 第 2 轮缺 R 一行
    tick_all(r2, tmp_path, clean=True)
    assert item_of(r2, "era")["must_result"]["R"] == "✓"
    with pytest.raises(SystemExit, match="2 轮"):
        rr.main(["new", str(ep), "--after", str(r2), "--changes", "再改"])


def test_failed_conclusion_cannot_be_overridden_by_a_quote(tmp_path):
    ep = make_episode(tmp_path)
    ok, msg = rr.can_submit(ep, ["ep01_s1_st1"])
    assert not ok and "pregen" in msg
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1,ep01_s2"]); run, = runs(ep)
    with pytest.raises(SystemExit, match="收轮"):
        rr.main(["conclude", str(run)])
    tick_all(run, tmp_path)
    assert rr.main(["conclude", str(run)]) == 0
    d = load(run)
    assert d["state"] == "已收轮" and (run / "结果.md").is_file()          # 每轮收轮不等用户 review（用户 2026-11-08）
    assert d["verdict"]["result"] == "不可出片" and d["verdict"]["reasons"]   # 默认 ROWS 有重出 → 严重问题未处理
    res = (run / "结果.md").read_text(encoding="utf-8")
    assert "评分汇总" in res and "| P1 手数 | 3 |" in res and "抽查" not in res
    assert "问题清单" in res and (run / "issues.json").is_file()
    assert not rr.can_submit(ep, ["ep01_s1_st1"])[0]
    with pytest.raises(SystemExit):
        rr.main(["confirm", str(run), "--quote", "任意文字"])
    assert rr.main(["gate", str(run)]) == 1
    assert not rr.can_submit(ep, ["ep01_s3_st1"])[0]


def test_changed_materials_void_the_checklist(tmp_path):
    ep = make_episode(tmp_path); rr.main(["new", str(ep), "--stage", "filming"]); run, = runs(ep)
    it = load(run)["items"][-1]
    (ep / "_internal/scene_shots/ep01_s1.json").write_text("{}")
    rep = tmp_path / "r.md"; rep.write_text(report5(it), encoding="utf-8")
    with pytest.raises(SystemExit, match="作废"):
        rr.main(["tick", str(run), it["id"], "--slot", "a", "--report", str(rep), "--by", f"kimi/{it['id']}__a"])
    assert rr.main(["gate", str(run)]) == 1
    assert load(run)["state"] == "已作废"


def test_dialogue_has_a_blind_native_ear_reviewer_on_current_runtime(tmp_path):
    """母语听感盲审只读 lines.md，在主会话对应的独立上下文执行。"""
    ep = make_episode(tmp_path)
    edit_shot(ep, "ep01_s1", action="她转身", dialogue="Riley：We'll still be reading it.")
    assert rr.main(["new", str(ep), "--stage", "pregen"]) == 0
    run, = runs(ep)
    items = {x["id"]: x for x in load(run)["items"]}
    ear = items["native_ear"]
    assert ear["blind"] and "prefer_model" not in ear and [m["id"] for m in ear["must"]][0] == "N1"
    assert list(ear["slots"]) == ["a"] and ear["slots"]["a"]["runner"] == "kimi"
    task = (run / "items/native_ear__a.md").read_text(encoding="utf-8")
    assert "lines.md" in task and "codex exec" not in task and "kimi 单审" in task
    assert "英语母语观众，盲审" in (run / "items/native_ear__a.md").read_text(encoding="utf-8")
    assert "We'll still be reading it." in (run / "materials/lines.md").read_text(encoding="utf-8")
    roster = json.loads(rr.ROSTER.read_text(encoding="utf-8"))
    assert all(law.get("mechanisms") for law in roster["laws"].values())


def test_run_for_one_scene_is_not_voided_by_edits_to_another_scene(tmp_path):
    """follow-up 036：一场一场走出片前循环；只改别的场不作废本单，改本场就作废。"""
    ep = make_episode(tmp_path)
    assert rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1"]) == 0
    run, = runs(ep)
    edit_shot(ep, "ep01_s2", action="别的场改了")
    assert rr.stale_files(load(run)) == []
    edit_shot(ep, "ep01_s1", action="本场改了")
    assert any(k.endswith("scene_assets.json#ep01_s1") for k in rr.stale_files(load(run)))


def test_must_id_r_is_not_matched_inside_riley():
    """follow-up 036：必查项 R 不能配到含「Riley」的 C1 行。"""
    text = "## 必查项\n- C1 ✗ Riley 的视线不对\n- R ✓ 上一轮都改好了\n\n| 镜头 | 严重度 |\n"
    got, missing = rr.parse_must(text, [{"id": "C1", "text": ""}, {"id": "R", "text": ""}])
    assert got == {"C1": "✗", "R": "✓"} and missing == []


def test_other_tables_in_a_report_are_not_counted_as_findings():
    """follow-up 036：报告里附的道具状态表不算问题行。"""
    text = ("| 镜头 | 严重度 |\n|---|---|\n| s1_st1 | 记录 |\n\n道具状态：\n\n| 镜头 | 进场 | 出场 |\n|---|---|---|\n"
            "| s1_st1 | 9 枚 | 9 枚 |\n| s1_st2 | 9 枚 | 9 枚 |\n")
    counts, rows, _ = rr.parse_report(text)
    assert rows == 1 and counts["记录"] == 1
    assert len(rr.parse_rows(text)) == 1


def test_dispatch_records_which_agent_reviewed_with_what_instructions(tmp_path):
    """follow-up 036：审查单记下每一步由哪个独立 agent 审、用的什么指令与依据，并能补登它的回复；v5 记到各自的审稿位。"""
    ep = make_episode(tmp_path); rr.main(["new", str(ep), "--stage", "filming"]); run, = runs(ep)
    prompt = tmp_path / "p.md"; prompt.write_text("Read the task file and do it.", encoding="utf-8")
    reply = tmp_path / "r.md"; reply.write_text("审完，已打勾。", encoding="utf-8")
    with pytest.raises(SystemExit):
        rr.main(["dispatch", str(run), "era", "--slot", "judge", "--runner", "x", "--model", "y", "--prompt-file", str(prompt)])
    assert rr.main(["dispatch", str(run), "era", "--slot", "a", "--runner", "kimi", "--model", "kimi",
                    "--prompt-file", str(prompt)]) == 0
    assert rr.main(["dispatch", str(run), "era", "--slot", "a", "--reply-file", str(reply)]) == 0
    era = item_of(run, "era")
    rec, = era["slots"]["a"]["agents"]
    assert rec["model"] == "kimi" and rec["reply"] == "审完，已打勾。" and any("review_roster" in s for s in rec["skills"])
    assert any("items/era__a.md" in s for s in rec["skills"]) and rec["prompt"] == "agents/era__a_1.md"
    assert (run / rec["prompt"]).read_text(encoding="utf-8").startswith("Read the task file")
    mirror, = era["agents"]
    assert mirror["slot"] == "a" and mirror["reply"] == "审完，已打勾。" and "b" not in era["slots"]


# ---------------------------------------------------------------- v5：rubric、代登记、对比、裁决、问题清单、方案


def test_rubric_validation(tmp_path):
    ep = make_episode(tmp_path); rr.main(["new", str(ep), "--stage", "filming"]); run, = runs(ep)
    it = item_of(run, "era")
    rep = tmp_path / "era.md"

    def t(text):
        rep.write_text(text, encoding="utf-8")
        return rr.main(["tick", str(run), "era", "--slot", "a", "--report", str(rep), "--by", "kimi/era__a"])

    def swap(line_id, new):
        return "\n".join(new if ln.startswith(f"- {line_id} ") else ln for ln in report5(it).splitlines())
    with pytest.raises(SystemExit, match="缺这些维度：E7"):
        t("\n".join(ln for ln in report5(it).splitlines() if not ln.startswith("- E7 ")))
    with pytest.raises(SystemExit, match="E2 打了 3 分但没有证据"):
        t(swap("E2", "- E2 3"))
    with pytest.raises(SystemExit, match="E2 打了 2 分但没有证据"):
        t(swap("E2", "- E2 2 证据：好"))
    with pytest.raises(SystemExit, match="E4 打 1 分"):
        t(report5(it, {"E4": 1}, clean=True))
    with pytest.raises(SystemExit, match="E5 打 0 分"):
        t(swap("E5", "- E5 0"))
    with pytest.raises(SystemExit, match="不在 0–3"):
        t(swap("E6", "- E6 4 证据：s1_st1 第3格逐格核过"))
    assert t(swap("E1", "- **E1**：3分 证据: s1_st1 首帧放大核过器物")) == 0
    a = item_of(run, "era")["slots"]["a"]
    assert a["scores"]["E1"] == {"score": 3, "evidence": "s1_st1 首帧放大核过器物"}


@pytest.mark.parametrize("form", ["no_slots", "dual", "other_runner", "v2", "judge", "empty"])
def test_historical_review_is_read_only_and_cannot_authorize(tmp_path, form):
    ep = make_episode(tmp_path)
    rr.main(["new", str(ep), "--stage", "pregen"])
    run, = runs(ep)
    data = load(run)
    it = data["items"][0]
    if form == "no_slots":
        it.pop("slots")
    elif form == "dual":
        it["slots"]["b"] = {**it["slots"]["a"], "slot": "b"}
    elif form == "other_runner":
        it["slots"]["a"]["runner"] = "unknown"
    elif form == "v2":
        data["version"] = 2
    elif form == "judge":
        it["judge"] = {"status": "done"}
    else:
        data["items"] = []
    data["state"] = "用户已确认出片"
    path = run / rr.CHECKLIST
    path.write_text(json.dumps(data), encoding="utf-8")
    frozen = path.read_bytes()
    assert rr.main(["status", str(run)]) == 0
    assert rr.main(["gate", str(run)]) == 1
    assert not rr.can_submit(ep, ["ep01_s1_st1"])[0]
    for args in (["dispatch", str(run), it["id"]], ["tick", str(run), it["id"], "--by", "kimi/x", "--report", "x"],
                 ["conclude", str(run)],
                 ["new", str(ep), "--after", str(run), "--changes", "x"]):
        with pytest.raises(SystemExit, match="只读"):
            rr.main(args)
    assert path.read_bytes() == frozen


@pytest.mark.parametrize("cmd", ["adjudicate", "drop-slot", "migrate", "confirm"])
def test_retired_review_commands_are_gone(cmd):
    with pytest.raises(SystemExit) as e:
        rr.main([cmd, "review"])
    assert e.value.code == 2


ERA_A = HEAD + ("| s1_st1 | 1 | 时代·E2 | 可剪 | ② | 第3格 有百叶窗 | 改场景图（便宜） |\n"
                "| s3_st1 | 3 | 时代·招牌 | 重出 | ③ | 招牌上有字母 | 重出（要积分） |\n"
                "| s2_st1 | 2 | 时代·其他 | 存疑 | ④ | 第4格看不清 | 放大核实 |\n"
                "| s4_st1 | 4 | 时代·杂项 | 记录 | ④ | 小瑕疵 | 不改 |")


def era_issue_run(tmp_path: Path) -> tuple[Path, Path]:
    """E1 0 分、E3 关键维度 1 分均属严重问题，另有可剪、存疑与记录行。"""
    ep = make_episode(tmp_path); rr.main(["new", str(ep), "--stage", "filming"]); run, = runs(ep)
    d = load(run)
    era = next(x for x in d["items"] if x["id"] == "era")
    next(r for r in era["rubric"] if r["id"] == "E3")["critical"] = True
    (run / "checklist.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    tick_all(run, tmp_path, clean=True, skip=("era",))
    era = item_of(run, "era")
    assert tick5(run, tmp_path, era, "a", report5(era, {"E1": 0, "E2": 1, "E3": 1}, rows=ERA_A)) == 0
    return ep, run


def test_issues_derivation_classification_and_dedupe(tmp_path):
    ep, run = era_issue_run(tmp_path)
    assert rr.main(["issues", str(run)]) == 0
    issues = json.loads((run / "issues.json").read_text(encoding="utf-8"))["issues"]
    by = {i["dimension"].split()[0] if i["key"].startswith("dim:") else i["shots"][0]: i for i in issues}
    assert sorted(by) == ["E1", "E2", "E3", "s2_st1", "s3_st1", "s4_st1"]
    assert [i["id"] for i in issues] == ["I1", "I2", "I3", "I4", "I5", "I6"] and issues[0]["level"] == "critical"
    assert by["E1"]["level"] == "critical" and by["E1"]["scores"] == {"a": 0, "b": None, "final": 0}
    assert by["E2"]["level"] == "major" and by["E2"]["shots"] == ["s1_st1"] and by["E2"]["cost"] == "便宜"
    assert any("有百叶窗" in e for e in by["E2"]["evidence"]) and any(e.startswith("a（1 分）") for e in by["E2"]["evidence"])
    assert by["E3"]["level"] == "critical" and any(e.startswith("a（1 分）") for e in by["E3"]["evidence"])
    s3 = by["s3_st1"]
    assert s3["level"] == "critical" and s3["cost"] == "要积分" and len(s3["rows"]) == 1
    assert {"kimi/era__a"} == set(s3["sources"]) and s3["fix"] == "重出（要积分）" and s3["status"] == "open"
    assert by["s2_st1"]["level"] == "verify" and by["s4_st1"]["level"] == "minor"
    md = (run / "issues.md").read_text(encoding="utf-8")
    assert "| I1 | 严重 |" in md and "要积分" in md
    assert rr.main(["fix", str(run), "I1", "--solution", "重画首帧", "--status", "planned"]) == 0
    assert rr.main(["issues", str(run)]) == 0                  # 重推不丢方案与编号
    again = json.loads((run / "issues.json").read_text(encoding="utf-8"))["issues"]
    assert [i["id"] for i in again] == [i["id"] for i in issues] and again[0]["status"] == "planned" and again[0]["solution"] == "重画首帧"


def test_next_round_refused_while_critical_open_and_changes_built_from_solutions(tmp_path):
    ep, run = era_issue_run(tmp_path)
    rr.main(["issues", str(run)])
    with pytest.raises(SystemExit, match="严重 / 主要"):
        rr.main(["new", str(ep), "--after", str(run), "--changes", "改了"])
    with pytest.raises(SystemExit, match="--reason"):
        rr.main(["fix", str(run), "I1", "--solution", "不改", "--status", "wontfix"])
    issues = json.loads((run / "issues.json").read_text(encoding="utf-8"))["issues"]
    must = [i for i in issues if i["level"] in ("critical", "major")]
    for i in must[:-1]:
        rr.main(["fix", str(run), i["id"], "--solution", f"已改 {i['dimension']}", "--status", "implemented"])
    with pytest.raises(SystemExit, match="1 个"):
        rr.main(["new", str(ep), "--after", str(run)])
    rr.main(["fix", str(run), must[-1]["id"], "--solution", "保留现状", "--status", "wontfix", "--reason", "要积分，交用户决定"])
    assert rr.main(["new", str(ep), "--after", str(run), "--changes", "另外改了工具"]) == 0
    r2 = runs(ep)[-1]
    assert r2.name.endswith("_r2")
    ch = (r2 / "changes.md").read_text(encoding="utf-8")
    assert all(f"已改 {i['dimension']}" in ch for i in must[:-1]) and "要积分，交用户决定" in ch and "另外改了工具" in ch
    prev = (r2 / "previous.md").read_text(encoding="utf-8")
    assert "I1" in prev and "s3_st1" in prev and "## 时代与世界观" in prev
    assert load(r2)["changes"] == ch.split("\n\n", 1)[1].strip()


def test_gate_reports_open_critical_issues_after_conclude(tmp_path, capsys):
    ep, run = era_issue_run(tmp_path)
    assert rr.main(["gate", str(run)]) == 0                    # 审完未收轮：闸门只看是否审完
    assert rr.main(["conclude", str(run)]) == 0
    res = (run / "结果.md").read_text(encoding="utf-8")
    assert "时代与世界观" in res and "| E1 器物 | 0 |" in res and "| E3 服饰与发型 | 1 |" in res
    capsys.readouterr()
    assert rr.main(["gate", str(run)]) == 1
    assert "未处理的严重（critical）问题 3 个" in capsys.readouterr().out
    for i in json.loads((run / "issues.json").read_text(encoding="utf-8"))["issues"]:
        if i["level"] == "critical":
            rr.main(["fix", str(run), i["id"], "--solution", "改好了", "--status", "implemented"])
    # 记录方案不会将当轮未通过的结论自动改为通过。
    assert rr.main(["gate", str(run)]) == 1
    assert load(run)["verdict"]["result"] == "不可出片"


# ---------------------------------------------------------------- 修复页
def put_frame(ep: Path, sid: str, st: str, data: bytes, archive: str = "", mtime: float | None = None) -> Path:
    """写一张首帧（或归档到 planning/<archive>/）；mtime 给了就改修改时间。"""
    pl = ep / f"scenes/{sid}/shots/{st}/planning"
    f = (pl / archive if archive else pl) / f"{st}_first_frame.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(data)
    if mtime is not None:
        os.utime(f, (mtime, mtime))
    return f


def put_prompt(ep: Path, sid: str, st: str, text: str) -> None:
    folder = ep / "previews" / sid
    folder.mkdir(parents=True, exist_ok=True)
    p = folder / "prompt.txt"
    p.write_text(text, encoding="utf-8")
    scene = sid.split("_")[-1]
    group = dict(id=sid + "_" + st, seconds=8, shots=[dict(part="ep01", item=1)], inputs=[],
                 promptPath=str(p), promptSha256=rr.sha(p),
                 promptSpec=dict(shots=[dict(positions="门口", beats=[], camera="前", light="暖", dialogue=[])]))
    source = folder / "preview.json"
    source.write_text(json.dumps(dict(seedance=dict(groups=[group]), items=[dict(chapter=scene, shot=st)])))
    b = ep / "_internal/scene_reviews" / sid / "shot_inputs.json"
    b.parent.mkdir(parents=True, exist_ok=True)
    b.write_text(json.dumps(dict(source=str(source), sha256=rr.sha(source))))


def edit_shot(ep: Path, sid: str, **fields) -> None:
    reg = ep / "_internal/scene_assets.json"
    data = json.loads(reg.read_bytes())
    scene = data["scenes"][sid]
    path = ep / "_internal/scene_shots" / scene["sheet"]
    sheet = json.loads(path.read_bytes())
    sheet["shots"][0].update(fields)
    path.write_text(json.dumps(sheet))
    scene["sha256"] = rr.sha(path)
    reg.write_text(json.dumps(data))


def set_action(ep: Path, sid: str, text: str) -> None:
    edit_shot(ep, sid, action=text)


def test_new_snapshots_reviewed_materials(tmp_path):
    """修复页的「修复前」：new 把每场分镜、每镜 prompt、首帧路径与 sha 存进 materials/snapshot/。"""
    ep = make_episode(tmp_path)
    set_action(ep, "ep01_s1", "她转身。看城门。")
    put_frame(ep, "ep01_s1", "st1", b"OLD-FRAME")
    put_prompt(ep, "ep01_s1", "st1", "ep01_s1_st1\n画面：她转身")
    assert rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1,ep01_s2"]) == 0
    run, = runs(ep)
    snap = run / "materials/snapshot"
    assert json.loads((snap / "filming_ep01_s1.json").read_text(encoding="utf-8"))["shots"][0]["action"] == "她转身。看城门。"
    assert (snap / "filming_ep01_s2.json").is_file() and not (snap / "filming_ep01_s3.json").exists()
    assert (snap / "prompts/ep01_s1_st1.txt").read_text(encoding="utf-8").startswith("ep01_s1_st1")
    ff = json.loads((snap / "first_frames.json").read_text(encoding="utf-8"))
    assert ff["ep01_s1_st1"]["sha256"] == hashlib.sha256(b"OLD-FRAME").hexdigest() and ff["ep01_s1_st1"]["path"].endswith("planning/st1_first_frame.png")
    assert "ep01_s2_st1" not in ff                                 # s2 还没有首帧


def test_fix_records_files_and_before_after_pairs(tmp_path):
    ep, run = era_issue_run(tmp_path)
    rr.main(["issues", str(run)])
    old = put_frame(ep, "ep01_s1", "st1", b"A", archive="_r1"); new = put_frame(ep, "ep01_s1", "st1", b"B")
    with pytest.raises(SystemExit, match="成对"):
        rr.main(["fix", str(run), "I1", "--solution", "x", "--before", str(old)])
    with pytest.raises(SystemExit, match="图不存在"):
        rr.main(["fix", str(run), "I1", "--solution", "x", "--before", str(old), "--after", str(tmp_path / "nope.png")])
    assert rr.main(["fix", str(run), "I1", "--solution", "重画首帧", "--status", "implemented", "--by", "Kimi Code",
                    "--file", str(ep / "_internal/scene_assets.json"), "--file", str(new), "--before", str(old), "--after", str(new)]) == 0
    i = json.loads((run / "issues.json").read_text(encoding="utf-8"))["issues"][0]
    assert [Path(f).name for f in i["files"]] == ["scene_assets.json", "st1_first_frame.png"]
    assert i["frames"] == [{"before": rr.rel(old), "after": rr.rel(new)}]
    h = i["history"][-1]
    assert h["by"] == "Kimi Code" and len(h["files"]) == 2 and h["frames"] == i["frames"]
    rr.main(["fix", str(run), "I1", "--solution", "重画首帧（再改）", "--status", "implemented", "--file", str(ep / "_internal/scene_assets.json")])
    assert len(json.loads((run / "issues.json").read_text(encoding="utf-8"))["issues"][0]["files"]) == 2    # 去重


def corrections_chain(tmp_path: Path) -> tuple[Path, Path]:
    """第 1 轮：每类都报 s1_st1 物理重出 → fix 全部严重 / 主要 → 改分镜、重画首帧（旧图归档 _r1）。"""
    ep = make_episode(tmp_path)
    set_action(ep, "ep01_s1", "她站着。看城门。")
    put_frame(ep, "ep01_s1", "st1", b"FRAME-R1")
    put_frame(ep, "ep01_s2", "st1", b"S2-SAME")
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1,ep01_s2"]); r1, = runs(ep)
    tick_all(r1, tmp_path)
    rr.main(["issues", str(r1)])
    for i in json.loads((r1 / "issues.json").read_text(encoding="utf-8"))["issues"]:
        if i["level"] in ("critical", "major"):
            rr.main(["fix", str(r1), i["id"], "--solution", "改分镜、重画首帧", "--status", "implemented", "--file", str(ep / "_internal/scene_assets.json")])
    pl = ep / "scenes/ep01_s1/shots/st1/planning"
    (pl / "_r1").mkdir()
    os.replace(pl / "st1_first_frame.png", pl / "_r1/st1_first_frame.png")
    put_frame(ep, "ep01_s1", "st1", b"FRAME-R2")
    set_action(ep, "ep01_s1", "她转身。看城门。")
    return ep, r1


def tick_r2(r2: Path, tmp: Path) -> None:
    """第 2 轮：物理仍报 s1_st1 物理可剪，其余各类干净。"""
    for it in load(r2)["items"]:
        rows = HEAD + "| s1_st1 | 1 | 物理 | 可剪 | ② | 还是没改好 | 改 |" if it["law"] == "physics" else ""
        assert tick5(r2, tmp, it, "a", report5(it, clean=not rows, rows=rows, r=True)) == 0


def test_corrections_before_after_diff_and_next_round_verification(tmp_path, capsys):
    ep, r1 = corrections_chain(tmp_path)
    assert rr.main(["corrections", str(r1)]) == 0             # 还没开下一轮：修复后＝现行，全部待复核
    doc = json.loads((r1 / "corrections.json").read_text(encoding="utf-8"))
    s1 = next(x for x in doc["shots"] if x["key"] == "ep01_s1_st1")
    assert s1["frame"]["changed"] and s1["frame"]["before"]["label"] == "_r1" and s1["frame"]["after"]["label"] == "现行"
    assert s1["frame"]["before"]["sha256"] == hashlib.sha256(b"FRAME-R1").hexdigest()
    act = next(f for f in s1["spec"]["fields"] if f["field"] == "action")
    assert act["before"] == "她站着。看城门。" and "-她站着。" in act["diff"] and "+她转身。" in act["diff"] and " 看城门。" in act["diff"]
    s2 = next(x for x in doc["shots"] if x["key"] == "ep01_s2_st1")
    assert not s2["frame"]["changed"] and not s2["spec"]["changed"]
    assert doc["corrections"] and all(c["verification"]["status"] == "待复核" for c in doc["corrections"])
    crit = [c for c in doc["corrections"] if c["level"] == "critical"]
    assert crit and all(c["keys"] == ["ep01_s1_st1"] and c["files"][0].endswith("scene_assets.json") for c in crit)
    assert doc["summary"]["frames_changed"] == 1 and doc["summary"]["by_verification"]["待复核"] == len(doc["corrections"])
    md = (r1 / "corrections.md").read_text(encoding="utf-8")
    assert "### ep01_s1_st1" in md and "```diff" in md and "_r1" in md
    assert load(r1)["corrections"] == "corrections.json" and load(r1)["log"][-1]["event"] == "corrections"
    first = (r1 / "corrections.json").read_text(encoding="utf-8"); n_log = len(load(r1)["log"])
    time.sleep(1.1)
    capsys.readouterr()
    assert rr.main(["corrections", str(r1)]) == 0              # 重跑幂等：内容不变就不改时间、不加 log
    assert (r1 / "corrections.json").read_text(encoding="utf-8") == first and len(load(r1)["log"]) == n_log
    assert "内容没变" in capsys.readouterr().out
    assert rr.main(["new", str(ep), "--after", str(r1)]) == 0
    r2 = runs(ep)[-1]
    tick_r2(r2, tmp_path)
    assert rr.main(["corrections", str(r1)]) == 0
    doc = json.loads((r1 / "corrections.json").read_text(encoding="utf-8"))
    assert doc["child"] == rr.rel(r2) and doc["child_state"] == "已完成"
    s1 = next(x for x in doc["shots"] if x["key"] == "ep01_s1_st1")
    assert s1["frame"]["after"]["sha256"] == hashlib.sha256(b"FRAME-R2").hexdigest() and "下一轮" in s1["frame"]["after"]["how"]
    assert all(c["files"] for c in doc["corrections"] if c["level"] == "critical")        # 开下一轮重推问题清单不丢 --file
    v = {c["law"]: c["verification"] for c in doc["corrections"] if c["level"] == "critical"}
    assert v["physics"]["status"] == "复核仍有问题" and any("可剪" in h for h in v["physics"]["how"]) and v["physics"]["rows"]
    assert v["era"]["status"] == "已复核通过" and any("R ✓" in h for h in v["era"]["how"])
    assert doc["summary"]["by_verification"]["复核仍有问题"] >= 1 and doc["summary"]["by_verification"]["待复核"] == 0


def test_corrections_for_old_runs_use_archives_by_time_and_spec_md(tmp_path):
    """旧单没有快照：修复前取审查开始时已在的那版首帧（按修改时间，含 _r1 等归档）和 materials/shots 的 spec.md；
    修复后取下一轮开始时的那版和下一轮的 spec.md。没有 issues.json 的旧单从问题表现推，方案配下一轮 changes.md。"""
    ep, r1 = corrections_chain(tmp_path)
    rr.main(["new", str(ep), "--after", str(r1)]); r2 = runs(ep)[-1]
    for r in (r1, r2):
        shutil.rmtree(r / "materials/snapshot")
    t0 = rr.dt.datetime.fromisoformat(load(r1)["created_at"]).timestamp()
    os.utime(ep / "scenes/ep01_s1/shots/st1/planning/_r1/st1_first_frame.png", (t0 - 60, t0 - 60))
    os.utime(ep / "scenes/ep01_s1/shots/st1/planning/st1_first_frame.png", (t0 + 60, t0 + 60))
    put_frame(ep, "ep01_s1", "st1", b"FRAME-R2", archive="_r2", mtime=t0 + 60)
    put_frame(ep, "ep01_s1", "st1", b"FRAME-R3", mtime=t0 + 600)           # 第 2 轮之后又重画：不算第 1 轮的修复
    d2 = load(r2); d2["created_at"] = rr.dt.datetime.fromtimestamp(t0 + 120).isoformat(timespec="seconds")
    (r2 / "checklist.json").write_text(json.dumps(d2, ensure_ascii=False), encoding="utf-8")
    (r2 / "changes.md").write_text("# 改了什么\n\n### physics\n- physics · s1_st1 · 物理 → 第 1 轮之后已改成转身\n", encoding="utf-8")
    (r1 / "issues.json").unlink()
    doc = rr.build_corrections(r1, load(r1))
    s1 = next(x for x in doc["shots"] if x["key"] == "ep01_s1_st1")
    assert s1["frame"]["before"]["label"] == "_r1" and s1["frame"]["after"]["label"] == "_r2"
    assert s1["frame"]["after"]["sha256"] == hashlib.sha256(b"FRAME-R2").hexdigest()
    assert s1["spec"]["before_source"].endswith("materials/shots/ep01_s1_st1/spec.md") and s1["spec"]["after_source"].endswith("s1_st1/spec.md")
    assert [f["field"] for f in s1["spec"]["fields"]] == ["action"]
    assert doc["issues_source"].startswith("推导") and doc["changes_md"].endswith("changes.md")
    assert doc["corrections"] and all(c["law"] == "physics" for c in doc["corrections"])      # changes.md 只写了物理的方案
    assert doc["corrections"][0]["solution"] == "第 1 轮之后已改成转身" and doc["corrections"][0]["solution_source"] == "changes.md"


def test_shot_keys_and_spec_md_parsing():
    assert rr.shot_keys("s3_st3", []) == ["s3_st3"]
    assert rr.shot_keys("s1_st3→s1_st5", []) == ["s1_st3", "s1_st5"]
    assert rr.shot_keys("s1 全场（st3、st4、st5）", []) == ["s1_st3", "s1_st4", "s1_st5"]
    assert rr.shot_keys("st4", ["s1"]) == ["s1_st4"] and rr.shot_keys("st4", ["s1", "s2"]) == []
    assert rr.parse_spec_md("- 设计时长：7 秒；出场：c1, c2；单拍\n\n## 分镜规格\n**动作**：走。\n停。\n**台词**：（无）\n") == \
        {"duration": "7", "cast": "c1, c2", "action": "走。\n停。", "dialogue": ""}


def test_conclude_closes_without_waiting_for_user_and_records_verdict(tmp_path):
    """用户 2026-11-08：每一次审查结果不需要 human gate——conclude 直接「已收轮」并记结论；用户只在出片时确认。"""
    ep = make_episode(tmp_path)
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1"]); run, = runs(ep)
    tick_all(run, tmp_path, clean=True)
    assert rr.main(["conclude", str(run)]) == 0
    d = load(run)
    assert d["state"] == "已收轮" and d["verdict"] == {"result": "可出片", "text": "没有未处理的严重问题", "reasons": []}
    assert "- 结论：可出片" in (run / "结果.md").read_text(encoding="utf-8")
    assert rr.main(["gate", str(run)]) == 0
    assert "已收轮" in rr.STATES and "待用户确认" not in rr.STATES
    with pytest.raises(SystemExit, match="已收轮"):
        tick5(run, tmp_path, item_of(run, "era"), "a", report5(item_of(run, "era"), clean=True))
    time.sleep(1.1)
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s2"]); r2 = runs(ep)[-1]
    tick_all(r2, tmp_path, clean=True)
    rr.main(["conclude", str(r2), "--verdict", "暂不建议出片：先修 st5"])     # 自己写的结论：结果按文字判
    assert load(r2)["verdict"]["result"] == "不可出片" and load(r2)["verdict"]["text"].startswith("暂不建议")


def test_closed_run_archive_still_supports_review_gate(tmp_path):
    ep = make_episode(tmp_path)
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1"]); run, = runs(ep)
    tick_all(run, tmp_path, clean=True)
    rr.main(["conclude", str(run)])
    files = [p for p in run.rglob("*") if p.is_file() and p.name not in {"checklist.json", "archive.jsonl"}]
    InternalArchive.pack(run, run / "archive.jsonl", files=files)
    for path in files:
        path.unlink()

    assert rr.main(["gate", str(run)]) == 0
    assert "结论：可出片" in rr.read_text(run / "结果.md")
    assert not (run / "issues.json").exists()
    assert rr.can_submit(ep, ["ep01_s1_st1"])[0]
    assert InternalArchive.check(run / "archive.jsonl") == len(files)


def test_review_gate_uses_latest_run_and_exact_shot_evidence(tmp_path):
    ep = make_episode(tmp_path)
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1"])
    r1, = runs(ep)
    tick_all(r1, tmp_path, clean=True)
    rr.main(["conclude", str(r1)])
    assert rr.can_submit(ep, ["ep01_s1_st1"])[0]
    assert not rr.can_submit(ep, ["ep02_s1_st1"])[0]
    assert not rr.can_submit(ep, ["ep01_s1_st2"])[0]
    assert not rr.can_submit(ep, ["s1_st1"])[0]
    time.sleep(1.1)
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1"])
    r2 = runs(ep)[-1]
    ok, msg = rr.can_submit(ep, ["ep01_s1_st1"])
    assert not ok and r2.name in msg
    tick_all(r2, tmp_path, clean=True)
    rr.main(["conclude", str(r2)])
    assert rr.can_submit(ep, ["ep01_s1_st1"])[0]
    report = r2 / load(r2)["items"][0]["slots"]["a"]["report"]
    report.write_text("altered")
    assert not rr.can_submit(ep, ["ep01_s1_st1"])[0]
    assert rr.main(["gate", str(r2)]) == 1


def test_pregen_cannot_review_an_unqualified_scene_or_use_legacy_materials(tmp_path):
    ep = make_episode(tmp_path)
    with pytest.raises(SystemExit, match="分集场号"):
        rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "s1"])
    (ep / "filming.json").write_text('{"content":{"scenes":[]}}')
    (ep / "prompts.json").write_text("{}")
    put_prompt(ep, "ep01_s1", "st1", "registered prompt")
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1"])
    run, = runs(ep)
    assert rr.stale_files(load(run)) == []
    (ep / "prompts.json").write_text("cannot become the submitted prompt")
    assert rr.stale_files(load(run)) == []
    (ep / "previews/ep01_s1/prompt.txt").write_text("stale")
    assert rr.stale_files(load(run))


@pytest.mark.single_review
def test_single_kimi_review_finishes_without_reconcile_or_judge(tmp_path):
    """模拟 Kimi 会话，每项只有一位审稿人，省略 --slot 也能凭独立报告完成。"""
    ep = make_episode(tmp_path)
    assert rr.main(["new", str(ep), "--stage", "filming"]) == 0
    run = runs(ep)[-1]
    it = load(run)["items"][0]
    assert list(it["slots"]) == ["a"] and it["slots"]["a"]["runner"] == "kimi"
    rep = run / it["slots"]["a"]["report"]; rep.parent.mkdir(exist_ok=True)
    rep.write_text(report5(it, scores={it["rubric"][0]["id"]: 1}), encoding="utf-8")
    assert rr.main(["tick", str(run), it["id"], "--report", str(rep), "--by", f"kimi/{it['id']}__a"]) == 0
    got = item_of(run, it["id"])
    assert got["status"] == "done" and "judge" not in got and got["final_scores"][it["rubric"][0]["id"]] == 1
    assert (run / got["report"]).read_text(encoding="utf-8").startswith(f"# {it['id']}") and "单审" in (run / got["report"]).read_text(encoding="utf-8")


def test_final_round_concludes_on_fixed_materials_with_accept_fixes(tmp_path):
    """follow-up 069：最后一轮修复后材料必然变；--accept-fixes 只在最后一轮、问题都登记后按修复后材料收轮，之后再变照样拦。"""
    ep = make_episode(tmp_path); rr.main(["new", str(ep), "--stage", "pregen"]); r1, = runs(ep)
    tick_all(r1, tmp_path)
    with pytest.raises(SystemExit, match="最后一轮"):
        accept = lambda r: rr.main(["conclude", str(r), "--accept-fixes"])
        (ep.parent.parent / "bible.md").write_text("# bible v1", encoding="utf-8")
        accept(r1)
    rr.main(["issues", str(r1)])
    for i in json.loads((r1 / "issues.json").read_text(encoding="utf-8"))["issues"]:
        rr.main(["fix", str(r1), i["id"], "--solution", "改好了", "--status", "implemented"])
    rr.main(["new", str(ep), "--after", str(r1), "--changes", "x"]); r2 = runs(ep)[-1]; tick_all(r2, tmp_path)
    (ep.parent.parent / "bible.md").write_text("# bible v3", encoding="utf-8")
    with pytest.raises(SystemExit, match="收轮"):
        rr.main(["conclude", str(r2)])                                    # 不加开关：材料变了照旧拦
    with pytest.raises(SystemExit, match="没登记"):
        rr.main(["conclude", str(r2), "--accept-fixes"])
    for i in json.loads((r2 / "issues.json").read_text(encoding="utf-8"))["issues"]:
        if i["level"] in ("critical", "major"):
            rr.main(["fix", str(r2), i["id"], "--solution", "改好了", "--status", "implemented"])
    assert rr.main(["conclude", str(r2), "--accept-fixes"]) == 0
    d = load(r2)
    assert d["state"] == "已收轮" and d["accepted_fixes"]["changed"] and d["reviewed_materials"] != d["materials"]
    assert "未经独立复审" in (r2 / "结果.md").read_text(encoding="utf-8")
    first = d["reviewed_materials"]
    (ep.parent.parent / "bible.md").write_text("# bible v3b", encoding="utf-8")       # 收轮后、确认前又补一处修复
    assert rr.main(["conclude", str(r2), "--accept-fixes"]) == 0
    d = load(r2)
    assert d["state"] == "已收轮" and d["reviewed_materials"] == first and rr.stale_files(d) == []
    assert rr.can_submit(ep, ["ep01_s1_st1"])[0]
    (ep.parent.parent / "bible.md").write_text("# bible v4", encoding="utf-8")
    assert not rr.can_submit(ep, ["ep01_s1_st1"])[0]


def test_real_roster_is_session_selected_single_review_everywhere():
    """新名册只声明单a，实际运行时由当前会话或显式参数决定。"""
    import json
    roster = json.loads((Path(__file__).resolve().parents[2] / ".agents/references/project/review_roster.json").read_text(encoding="utf-8"))
    for key, law in roster["laws"].items():
        revs = law.get("reviewers") or []
        assert len(revs) == 1, f"{key} 排了 {len(revs)} 位审稿人"
        assert revs[0]["runner"] == "auto" and revs[0]["model"] == "auto", key
    assert "adjudicator" not in roster and set(roster["scoring"]) == {"scale", "evidence_rule"}


def test_prepare_media_keeps_repeated_shot_segments_separate(tmp_path, monkeypatch):
    ep = tmp_path / "ep01"
    take = ep / "scenes/ep01_s1/shots/st2/renders/take1"
    take.mkdir(parents=True)
    (take / "take.mp4").write_bytes(b"video")
    edit = ep / "scenes/ep01_s1/edit/final"
    edit.mkdir(parents=True)
    events = [
        {"shot": "st2", "take": "take1", "in": 0, "out": 2, "reason": "第一段"},
        {"shot": "st2", "take": "take1", "in": 4, "out": 6, "reason": "第二段"},
    ]
    import hashlib
    for event in events:
        event["sha256"] = hashlib.sha256(b"video").hexdigest()
    (edit / "cut_v2.json").write_text(json.dumps({"stage": "final", "events": events}), encoding="utf-8")
    scene = {"location": "站", "time": "晨", "purpose": "登车",
             "shots": [{"id": "st2", "duration": 8, "cast": [], "action": "登车"}]}

    def fake_sheet(video, a, b, fps, out, w=320, cols=6):
        out.write_text("sheet", encoding="utf-8")

    def fake_frame(video, t, out, w=480):
        out.write_text("frame", encoding="utf-8")

    def fake_ff(args):
        Path(args[-1]).write_text("bounds", encoding="utf-8")

    monkeypatch.setattr(rr, "sheet", fake_sheet)
    monkeypatch.setattr(rr, "frame", fake_frame)
    monkeypatch.setattr(rr, "ff", fake_ff)
    index = rr.prepare_media(ep, {"cuts": {"ep01_s1": 2}, "scenes": {"ep01_s1": scene}}, ["ep01_s1"], tmp_path / "materials")

    first = tmp_path / "materials/shots/ep01_s1_st2__part1/spec.md"
    second = tmp_path / "materials/shots/ep01_s1_st2__part2/spec.md"
    assert "未做" in first.read_text(encoding="utf-8")
    assert "未做" in (tmp_path / "materials/scenes/ep01_s1_junctions.md").read_text(encoding="utf-8")
    assert "第一段" in first.read_text(encoding="utf-8")
    assert "第二段" in second.read_text(encoding="utf-8")
    assert any("s1_st2__part1" in line for line in index)
    assert any("s1_st2__part2" in line for line in index)


def test_frame_uses_accurate_seek(tmp_path, monkeypatch):
    calls = []

    def fake_ff(args):
        calls.append(args)
        Path(args[-1]).write_bytes(b"frame")

    monkeypatch.setattr(rr, "ff", fake_ff)
    rr.frame(Path("video.mp4"), 11.007, tmp_path / "frame.png")
    assert calls[0][:5] == ["-i", "video.mp4", "-ss", "11.007", "-frames:v"]


def test_frame_retries_before_last_frame(tmp_path, monkeypatch):
    calls = []

    def fake_ff(args):
        calls.append(args)
        if len(calls) == 2:
            Path(args[-1]).write_bytes(b"frame")

    monkeypatch.setattr(rr, "ff", fake_ff)
    rr.frame(Path("video.mp4"), 11.007, tmp_path / "frame.png")
    assert calls[1][3] == "10.907"


def test_local_review_covers_first_frame_and_insert(tmp_path):
    ep = make_episode(tmp_path)
    plan = ep / "scenes/ep01_s1/shots/st1/planning"
    (plan / "inserts").mkdir(parents=True)
    (plan / "st1_first_frame.png").write_bytes(b"first")
    insert = plan / "inserts/contact.png"
    insert.write_bytes(b"contact")
    path = rr.image_review_file(ep)
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({"method": "检查每张原图", "rubric": [
        {"id": "H1", "name": "连续", "question": "肩肘腕连续吗"}]}), encoding="utf8")
    assert rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1"]) == 0
    run, = runs(ep)
    item = item_of(run, "physics")
    assert [d["id"] for d in item["rubric"][-3:]] == ["H1", "IMG1", "IMG2"]
    assert "contact.png" in (run / item["slots"]["a"]["prompt"]).read_text(encoding="utf8")
    assert not rr.stale_files(load(run))
    insert.write_bytes(b"changed")
    assert rr.rel(insert) in rr.stale_files(load(run))
    item_text = report5(item, clean=True)
    with pytest.raises(SystemExit, match="IMG1"):
        tick5(run, tmp_path, item, "a", item_text.replace("IMG1 3 证据：", "IMG1 3 证据：待复核，"))

@pytest.mark.parametrize("flag", [None, "disabled", "required"])
def test_required_pregen_uses_one_review_for_the_exact_part_even_without_workflow(tmp_path, flag):
    from tools.video_review import require_scene_review

    ep = make_episode(tmp_path)
    owner = ep.parent.parent
    if flag:
        (owner / "workflow.json").write_text(json.dumps(dict(review_gate=flag)))
    source = ep / "previews/ep01_s1/preview.json"
    media = dict(items=[dict(chapter="s1", shot="st1")])
    selected = [dict(id="alt", shots=[dict(part="ep01", item=1)])]
    with pytest.raises(ValueError, match="缺少独立审查"):
        require_scene_review(owner, source, media, selected)
    put_prompt(ep, "ep01_s1", "st1", "current")
    rr.main(["new", str(ep), "--stage", "pregen", "--scenes", "ep01_s1"])
    run, = runs(ep)
    tick_all(run, tmp_path, clean=True)
    rr.main(["conclude", str(run)])
    require_scene_review(owner, source, media, selected)
    selected[0]["shots"][0]["part"] = "ep02"
    with pytest.raises(ValueError, match="未登记的镜头"):
        require_scene_review(owner, source, media, selected)
    selected[0]["shots"][0]["part"] = "ep01"
    edit_shot(ep, "ep01_s1", action="新动作")
    with pytest.raises(ValueError, match="被审材料已变"):
        require_scene_review(owner, source, media, selected)

def test_role_material_uses_registered_card_even_with_an_obsolete_folder(tmp_path):
    ep = make_episode(tmp_path)
    obsolete = ep.parent.parent / "2_世界观人设/characters/c1_decoy"
    obsolete.mkdir(parents=True)
    (obsolete / "c1_decoy.md").write_text("wrong")
    lay = rr.layout(ep, ["ep01_s1"])
    rr.roles_md(ep, lay, ["ep01_s1"], tmp_path)
    text = (tmp_path / "roles/c1.md").read_text(encoding="utf8")
    assert "ai_videos/demo/c1_young_card.png" in text
    assert "c1_decoy" not in text
