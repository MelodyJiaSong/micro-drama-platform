from pathlib import Path
p=Path('projects/ai_video_management/apps/ui/src/components/evals/EvalRunVerdict.tsx')
t=p.read_text('utf8').replace('import { EVAL_STATUS,','import { INDEPENDENT_CASES, EVAL_STATUS,')
t=t.replace('  const name = rows[0]?.task;', '''  const name = rows[0]?.task;
  const single = run.trials.length === 1 && run.status === "completed" ? run.trials[0] : undefined;
  const fixture = INDEPENDENT_CASES.find(item => item.slug === run.dataset.id);
  if (status === "inconclusive" && fixture && single && run.target.provider === "local-contract-probe" &&
      single.judgements?.length === 1 && single.judgements[0].grader_id === "fixture-pair-exact" &&
      single.trace === run.target.parameters.sha256 && /^[a-f0-9]{64}$/.test(single.trace)) {
    const ok = single.judgements[0].status === "pass" && single.output === '{"after": true, "before": false}';
    return <section className={"eval-verdict eval-verdict-" + (ok ? "pass" : "fail")} aria-label="评测结论">
      <p className="eval-verdict-label">独立快照 · 程序回归</p>
      <h2>{ok ? "PASS · 拒绝负例，接受正例" : "FAIL · 对照结果不符"}</h2>
      <h3>{fixture.label}</h3><p>{run.dataset.cases[0]?.input}</p>
      <p>只核对本例程序输出。通用观察结论仍为无法判定，不评价整片观感。</p>
    </section>;
  }''')
p.write_text(t,'utf8')
