"""qc_review 的审查单执行适配器：不代写报告、不代 tick、不修改评分规则。"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Event
from concurrent.futures import ThreadPoolExecutor

import review_run
import review_runtime
import review_codex

REPO = Path(__file__).resolve().parents[1]
AGENT = REPO / ".agents/agents/review-run-reviewer.md"


def inside(base: Path, value: str) -> Path:
    path = (base / value).resolve()
    if not path.is_relative_to(base.resolve()):
        raise ValueError(f"路径越界：{value}")
    return path


def pending(run: Path, ids: list[str]) -> list[dict]:
    data = review_run.load(run)
    if data.get("state") in review_run.CLOSED:
        raise ValueError("审查单已收轮，不能恢复")
    stale = review_run.stale_files(data)
    if stale:
        raise ValueError("被审材料已变，不能恢复旧审查单：" + "、".join(stale))
    known = {it["id"] for it in data["items"]}
    if set(ids) - known:
        raise ValueError("未知审稿项：" + "、".join(sorted(set(ids) - known)))
    result = []
    for it in data["items"]:
        if ids and it["id"] not in ids:
            continue
        slots = it.get("slots", {})
        if len(slots) != 1:
            raise ValueError(f"{it['id']} 不是单审，请按当前材料重新开单")
        slot, entry = next(iter(slots.items()))
        report = inside(run, entry["report"])
        if entry.get("status") == "done":
            if not report.is_file() or review_run.sha(report) != entry.get("report_sha"):
                raise ValueError(f"已打勾报告缺失或 SHA 改变：{it['id']}")
            continue
        if not re.fullmatch(r"[A-Za-z0-9_-]+", it["id"]) or slot != "a":
            raise ValueError("只支持合法代号的单审 a 位")
        prompt = inside(run, entry["prompt"])
        if not prompt.is_file() or not (run / "BRIEF.md").is_file():
            raise ValueError(f"任务书或 BRIEF 缺失：{it['id']}")
        result.append({"id": it["id"], "slot": slot, "report": report, "prompt": prompt})
    return result


def instruction(run: Path, item: dict, runner: str = "auto") -> str:
    runner = review_runtime.resolve(runner)
    work = run / "work" / f"{item['id']}__a"
    media_tools = "；".join(f"{name}={shutil.which(name) or '当前环境未找到'}" for name in ("ffmpeg", "ffprobe"))
    return (f"你是全新上下文的独立 {runner} 审稿人，只负责 {item['id']}__a。完整读任务书 {item['prompt']} 与 {run / 'BRIEF.md'}，"
            f"本次实际运行时为 {runner}；旧材料中 Kimi/Claude/Codex 固定身份和不可运行 tick 的旧说明仅作为历史，"
            "由本条本次运行时与命令覆盖；评分、必查项、盲审材料权限和闸门不变。"
            "文件一律按 UTF-8 读写；PowerShell 使用 Get-Content -Encoding utf8，Python 先设 PYTHONIOENCODING=utf-8。"
            "不要使用默认管道编码写中文文件；出现乱码先用明确 UTF-8 重新读取。"
            f"本机只读媒体工具绝对路径：{media_tools}；子进程 PATH 可能不同，请用这些完整路径。"
            "严格按它们的材料范围、审法与评分表完成独立审查。不要读其他审稿报告。"
            f"相对材料路径基于 {run}。仅可写报告 {item['report']} 和工作目录 {work}。"
            "禁止收费服务、联网、生成和任何其他文件修改。Bash 只用于本地只读检查、"
            "ffmpeg/ffprobe（只写本人 work），及下面这一条本人 tick 命令。"
            "不要执行任务书中其他修改命令。原始媒体或图片无法读取时记 0 分原因或存疑，不能凭规格推断通过。"
            "任务书若有不适用项，依原评分规则记录，不改规则。完成报告后由你自己运行：\n"
            + subprocess.list2cmdline([sys.executable, str(REPO / 'tools/review_run.py'), 'tick', str(run),
                                       item['id'], '--slot', 'a', '--report', str(item['report']),
                                       '--by', f"{runner}/{item['id']}__a"])
            + f"\n命令工作目录为 {REPO}。不得让调用者代打勾。最后回摘要、报告路径与 tick 实际结果。")


def invoke(prompt_file: Path, work: Path, output: Path, errors: Path, timeout: int,
           runner: str = "auto", run: Path | None = None, resume_id: str = "") -> int:
    """独立空 cwd；新任务不续会话，resume只恢复已绑定的原线程。

    Kimi采用专用agent契约；Codex另配置任务级权限。超时只结束本次PID树。
    """
    runner = review_runtime.resolve(runner)
    cli = review_runtime.executable(runner)
    empty_skills = work / "skills"
    empty_skills.mkdir()
    if runner == "kimi":
        command = [cli, "--agent-file", str(AGENT), "--skills-dir", str(empty_skills),
                   "-p", f"先用 Read 读取 {prompt_file}，严格执行这一份独立审查任务。", "--output-format", "text"]
    else:
        permission_args, evidence = review_codex.task_permissions(REPO, run, work, output.parent)
        output.with_name("runtime.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
        command = [cli, "--no-daemon", "exec", "--skip-git-repo-check", "-C", str(work), *permission_args,
                   "--json", "-o", str(output.with_suffix('.final.md'))]
        command += ["resume", resume_id, "-"] if resume_id else ["-"]
    with output.open("w", encoding="utf-8") as out, errors.open("w", encoding="utf-8") as err, prompt_file.open("r", encoding="utf-8") as prompt:
        proc = subprocess.Popen(command, cwd=work, stdin=prompt if runner == "codex" else subprocess.DEVNULL, stdout=out, stderr=err)
        try:
            return proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
            else:
                proc.kill()
            proc.wait()
            raise RuntimeError(f"{runner} 审查超时（{timeout} 秒），本次 PID {proc.pid} 已终止")


def review_reply(output: Path, runner: str) -> str:
    """Codex 的 JSON 事件含命令输出和图片，留在本机审计。清单只需原线程标识和最终回复。"""
    if runner != "codex":
        return output.read_text(encoding="utf-8", errors="replace") if output.exists() else ""
    binding = ""
    if output.is_file():
        with output.open(encoding="utf-8", errors="replace") as stream:
            for line in stream:
                if review_codex.session_from_log(line):
                    binding = line.strip() + "\n"
                    break
    final = output.with_suffix(".final.md")
    return binding + (final.read_text(encoding="utf-8") if final.is_file() else "")


def run_item(run: Path, item: dict, audit: Path, timeout: int, runner: str = "auto", resume_id: str = "") -> dict:
    runner = review_runtime.resolve(runner)
    name = item["id"]
    directory = audit / f"{name}_{dt.datetime.now():%Y%m%d-%H%M%S-%f}"
    directory.mkdir(parents=True)
    prompt = directory / "prompt.md"
    context = instruction(run, item, runner)
    if resume_id:
        context = (f"恢复你自己的独立审稿线程 {resume_id}；这不是第二位审稿人或新一轮审查。"
                   "你已有报告和判断保留；仅补上次被工具权限阻塞的核查、必要的报告更正及本人 tick。"
                   "本次使用正式任务级MXC最小权限profile，Python与FFmpeg安装目录只读，审查目录可写，网络关闭；不要请求扩大权限。\n" + context)
        if item["report"].is_file():
            shutil.copyfile(item["report"], directory / "previous_report.md")
    prompt.write_text(context, encoding="utf-8")
    result = {"item": name, "runner": runner, "status": "failed", "audit": str(directory), "resume_id": resume_id}
    dispatched = False
    try:
        # 逐项在调用前重新核对，done 项永不重审；所有 checklist 写操作经现有文件锁。
        if not pending(run, [name]):
            result["status"] = "skipped"
            return result
        review_run.main(["dispatch", str(run), name, "--slot", "a", "--runner", runner, "--model", runner,
                         "--prompt-file", str(prompt), "--context", (f"qc_review.py 恢复原独立线程 {resume_id}" if resume_id else f"qc_review.py 全新 {runner} 进程；独立空 cwd；不继承作者会话"),
                         "--note", (f"恢复同一独立审稿线程 {resume_id}；仅补受限步骤和本人tick" if resume_id else
                                    f"按任务书权限审查；报告和 tick 均由独立 {runner} 完成，协调者不代勾")])
        dispatched = True
        with tempfile.TemporaryDirectory(prefix="qc_checklist_") as tmp:
            rc = invoke(prompt, Path(tmp), directory / "stdout.log", directory / "stderr.log", timeout, runner, run, resume_id)
        if rc:
            detail = (directory / "stderr.log").read_text(encoding="utf-8", errors="replace")[-1600:].strip()
            raise RuntimeError(f"{runner} 退出码 {rc}：{detail}；见 {directory / 'stderr.log'}")
        data = review_run.load(run)
        s = next(x for x in data["items"] if x["id"] == name)["slots"]["a"]
        if s.get("status") != "done" or s.get("by") != f"{runner}/{name}__a":
            raise RuntimeError(f"{runner} 未完成本人 tick；不由协调者补勾")
        if review_run.stale_files(data) or review_run.sha(item["report"]) != s.get("report_sha"):
            raise RuntimeError("审查后材料或报告指纹不符，不能宣称完成")
        result["status"] = "done"
    except (OSError, RuntimeError, ValueError, SystemExit) as exc:
        result["error"] = str(exc)
        data = review_run.load(run)
        s = next(x for x in data["items"] if x["id"] == name)["slots"]["a"]
        if s.get("status") != "done":
            review_run.main(["fail", str(run), name, "--slot", "a", "--note", str(exc)])
    finally:
        (directory / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        reply = review_reply(directory / "stdout.log", runner)
        output = directory / "output.md"
        output.write_text(f"---\nworker_id: {name}__a\nstatus: {'complete' if result['status'] == 'done' else 'partial'}\n---\n\n"
                          + reply + "\n\n执行核验：" + json.dumps(result, ensure_ascii=False), encoding="utf-8")
        if dispatched:
            review_run.main(["dispatch", str(run), name, "--slot", "a", "--reply-file", str(output)])
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result


def prepare_native(run: Path, item: dict, audit: Path) -> dict:
    """准备任务不意味着已经委派/审过；原生fresh-context审稿人自行写报告与tick。"""
    name = item["id"]
    directory = audit / f"{name}_native_{dt.datetime.now():%Y%m%d-%H%M%S-%f}"
    directory.mkdir(parents=True)
    if item["report"].is_file():
        shutil.copyfile(item["report"], directory / "previous_report.md")
    prompt = directory / "prompt.md"
    prompt.write_text("原生 fresh-context 单审交接；必须 fork_turns=none，只接收本任务。"
                      "如已有未完成报告，此次是未完成项重派，不是恢复旧CLI线程；保留真实来源。"
                      "不要委派或调用其他模型；只写本人报告/work与执行本人tick。\n" + instruction(run, item, "codex"), encoding="utf-8")
    review_run.main(["dispatch", str(run), name, "--slot", "a", "--runner", "codex", "--model", "codex",
                     "--prompt-file", str(prompt), "--context", "原生Codex fresh-context待委派；fork_turns=none；不继承作者会话",
                     "--note", "只准备任务；未完成项可重派，非CLI resume；实际独立代理ID和回复须归档；本人tick前不算已审"])
    result = {"item": name, "runner": "codex", "status": "prepared", "transport": "native-fresh-context",
              "prompt": str(prompt), "report": str(item["report"]), "audit": str(directory),
              "reply_command": subprocess.list2cmdline([sys.executable, str(REPO / "tools/review_run.py"), "dispatch",
                                str(run), name, "--slot", "a", "--reply-file", str(directory / "reply.md")]),
              "next": "以fork_turns=none委派一位Codex；保存实际代理ID和原始回复到reply.md，再执行reply_command。禁止协调者代tick。"}
    (directory / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result


def execute(run: Path, ids: list[str], jobs: int, timeout: int, dry_run: bool, audit_dir: str, requested: str = "auto", resume_id: str = "", native_handoff: bool = False) -> int:
    runner = review_runtime.resolve(requested)
    if not run.is_relative_to(REPO) or not (run / "checklist.json").is_file():
        raise ValueError("必须指定仓库内的审查单目录")
    tasks = pending(run, ids)
    if native_handoff and (runner != "codex" or len(ids) != 1 or jobs != 1 or resume_id):
        raise ValueError("--native-handoff 仅支持单项Codex独立委派，--item一项、--jobs 1；不能与--resume-id合用")
    if resume_id:
        if runner != "codex" or len(ids) != 1 or len(tasks) != 1 or jobs != 1:
            raise ValueError("--resume-id 仅用于指定一个未完成Codex审稿项，--item一项且--jobs 1")
        saved = next(it for it in review_run.load(run)["items"] if it["id"] == ids[0])["slots"]["a"]
        latest = next((session for agent in reversed(saved.get("agents", []))
                       if (session := review_codex.session_from_log(agent.get("reply", "")))), None)
        if saved.get("runner") != "codex" or latest != resume_id:
            raise ValueError("resume-id 与本项最近一次独立Codex执行日志不符，不能恢复其他线程")
    if dry_run:
        for task in tasks:
            print(instruction(run, task, runner))
        return 0
    audit = inside(REPO / ".audit", audit_dir) if audit_dir else REPO / ".audit/adhoc_agents" / dt.date.today().isoformat() / "qc_review" / run.name
    if native_handoff:
        for item in tasks:
            prepare_native(run, item, audit)
        return 0
    stopped = Event()

    def launch(item: dict) -> dict:
        if stopped.is_set():
            return {"item": item["id"], "status": "skipped", "reason": "本批前项调用失败，保留待审，不再启动"}
        result = run_item(run, item, audit, timeout, runner, resume_id)
        if result["status"] == "failed":
            stopped.set()
        return result

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(launch, tasks))
    return 0 if all(r["status"] in ("done", "skipped") for r in results) else 1
