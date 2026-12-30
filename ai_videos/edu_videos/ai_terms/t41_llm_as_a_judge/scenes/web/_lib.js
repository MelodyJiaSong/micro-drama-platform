const T = EDU.tr;
const D = SCENE.data;
const titles = {
  5: ['大模型当裁判', 'LLM as a judge'], 6: ['结论，仍待验证', 'Verdicts need verification'], 7: ['不重跑，查原始记录', 'Audit the saved judgments'],
  8: ['50 题，每题 30 对', '50 questions, 30 pairs each'], 9: ['1,500 组 · 3,000 次评判', '1,500 pairs · 3,000 judgments'], 10: ['位置不等于身份', 'Position is not identity'], 11: ['读不出，单列', 'No verdict, reported'],
  12: ['234 组改判', '234 pairs changed verdicts'], 13: ['1,263 组一致', '1,263 pairs kept the same verdict'], 14: ['平局怎么算？', 'What counts as a conflict?'], 15: ['稳定不等于正确', 'Consistency is not accuracy'],
  16: ['先定分母', 'Define the denominator'], 17: ['首位获胜 54.6%', 'First position: 54.6%'], 18: ['首位获胜 ≠ 判得对', 'First-position wins ≠ accuracy'], 19: ['一致，也可能一起错', 'Agreement can still be wrong'],
  20: ['固定、换序、留痕', 'Freeze, swap, save'], 21: ['分子分母一起报', 'Report counts and denominators'], 22: ['不确定，不自动放行', 'No automatic approval'], 23: ['再验证正确性', 'Then verify correctness'], 24: ['变化后，重新审计', 'Rerun after changes'],
  25: ['换序复检', 'Recheck the judge'], 26: ['今天，换序再评一次', 'Swap and rerun today']
};
const sources = {
  5: 'Zheng et al. · 2023', 6: 'Zheng et al. · 2023', 7: 'MT-Bench · official judgments',
  8: 'MT-Bench · pair-v2 · turn 1', 9: 'MT-Bench · 1,500 / 1,500 swaps verified', 10: 'MT-Bench · identity mapping', 11: 'MT-Bench · 3 records without a verdict',
  12: 'MT-Bench · 234 / 1,497', 13: 'MT-Bench · 1,263 / 1,497', 14: 'MT-Bench · tie handling', 15: T('无人工结论或客观答案', 'No human or objective labels in this analysis'),
  16: T('仅完整配对', 'Complete pairs only'), 17: 'MT-Bench · 1,554 + 1,290 = 2,844', 18: 'Historical GPT-4 · pair-v2 · turn 1', 19: 'JudgeBench · correctness needs evidence',
  20: 'Engineering protocol · this episode', 21: 'Engineering protocol · this episode', 22: 'Engineering protocol · this episode', 23: 'JudgeBench · task-relevant validation', 24: 'Engineering protocol · this episode'
};
const text = (zh, en, cls = 'body') => `<div class="${cls}" data-zh="${zh}" data-en="${en}"></div>`;
const value = (v, suffix = '', decimals = 0) => `<div class="big" data-count="${v}" data-suffix="${suffix}" data-decimals="${decimals}">—</div>`;
const card = (zh, en, cls = '') => `<div class="card beat ${cls}">${text(zh, en, 'h2')}</div>`;
const metric = (v, zh, en, suffix = '', decimals = 0) => `<div class="metric beat">${value(v, suffix, decimals)}${text(zh, en, 'caption')}</div>`;
const row = html => `<div class="row">${html}</div>`;
const arrow = () => '<div class="arrow beat">→</div>';
function body(n) {
  if (n === 5) return row(card('题目 + 评分规则', 'Question + rubric') + arrow() + card('LLM', 'LLM') + arrow() + card('分数 · 胜负 · 评语', 'Score · winner · feedback'));
  if (n === 6) return row(card('≠ 人工偏好', '≠ human preference') + card('≠ 客观真相', '≠ objective truth'));
  if (n === 7) return row(card('MT-Bench', 'MT-Bench') + card('GPT-4 · 两种顺序', 'GPT-4 · two orders'));
  if (n === 8) return row(metric(50, '道题', 'questions') + metric(30, '组回答配对', 'answer pairs'));
  if (n === 9) return row(card('原始：A=模型一｜B=模型二', 'Original: A=model 1 | B=model 2') + card('反向：A=模型二｜B=模型一', 'Reversed: A=model 2 | B=model 1')) + row(card('回答内容相同', 'Identical answer text'));
  if (n === 10) return row(card('原始：A 胜 → 模型一', 'Original: A wins → model 1') + card('反向：A 胜 → 模型二', 'Reversed: A wins → model 2')) + row(card('位置标签 ≠ 固定身份', 'Position labels ≠ fixed identity'));
  if (n === 11) return row(metric(1500, '全部配对', 'Total pairs') + metric(3, '读不出，排除', 'No readable winner') + metric(1497, '完整配对', 'complete pairs'));
  if (n === 12) return row(metric(D.conflicts, '组前后改判', 'pairs in conflict') + metric(D.conflict_rate * 100, '冲突率', 'conflict rate', '%', 1)) + row(card('分母：1,497 个完整配对', 'Denominator: 1,497 complete pairs'));
  if (n === 13) return row(metric(1263, '组结论一致', 'consistent pairs') + metric(84.4, '一致占比', 'consistent share', '%', 1));
  if (n === 14) return row(card('平局 ↔ 胜负<br><span class=accent>冲突</span>', 'Tie ↔ win<br><span class=accent>conflict</span>') + card('平局 ↔ 平局<br><span class=good>一致</span>', 'Tie ↔ tie<br><span class=good>consistent</span>'));
  if (n === 15) return row(card('冲突率 ≠ 错误率', 'Conflict rate ≠ error rate') + card('一致率 ≠ 正确率', 'Consistency ≠ accuracy'));
  if (n === 16) return row(card('1,497 个完整配对', '1,497 complete pairs') + arrow() + card('2,844 次非平局评判', '2,844 non-tie judgments')) + row(card('平局不进分母', 'Exclude ties'));
  if (n === 17) return `<div class="bars"><div class="bar-row">${text('首位 1,554', 'First 1,554', 'h2')}<div class="track"><div class="fill first" style="width:54.641%"></div></div>${value(54.6, '%', 1)}</div><div class="bar-row">${text('后位 1,290', 'Second 1,290', 'h2')}<div class="track"><div class="fill second" style="width:45.359%"></div></div><div class="big static">45.4%</div></div>${text('分母：2,844 条非平局判决', 'Denominator: 2,844 non-tie judgments', 'caption center')}</div>`;
  if (n === 18) return row(card('不是回答质量', 'Not answer quality') + card('不是判对比例', 'Not accuracy')) + row(card('原因未证明', 'Cause unproven') + card('碰巧未排除', 'Chance not ruled out') + card('其他模型未知', 'Other models unknown'));
  if (n === 19) return row(card('别让模型独自决定', 'No approval by judge alone') + card('先验证，再通过', 'Verify before approval')) + row(card('人工复查', 'Human review') + card('客观测试', 'Objective tests'));
  if (n === 20) return row(card('固定配置', 'Freeze configuration') + arrow() + card('跑两种顺序', 'Run both orders') + arrow() + card('保存原始输出', 'Save raw outputs'));
  if (n === 21) return row(card('冲突数 / 完整配对', 'Conflicts / complete pairs') + card('首位胜 / 非平局判决', 'First wins / non-tie judgments'));
  if (n === 22) return row(card('冲突', 'Conflict') + card('程序出错', 'Program error') + card('读不出胜负', 'No readable winner') + arrow() + card('弃判 / 转人工', 'Abstain / human review'));
  if (n === 23) return row(card('客服：人工复查', 'Support: human review') + card('数学：参考答案 · 代码：测试', 'Math: reference answers · Code: tests'));
  if (n === 24) return row(card('模型', 'Model') + card('提示词', 'Prompt') + card('评分规则', 'Scoring rules') + card('题目与数据', 'Questions and data')) + row(card('重新审计', 'Rerun the audit'));
  if (n === 25) return row(card('原判', 'Original verdict') + card('换序后的判决', 'Verdict after the swap'));
  if (n === 26) return row(card('先看稳定性', 'Check consistency') + arrow() + card('再验正确性', 'Verify correctness separately'));
  return '';
}
function style() {
  return `<style>
  #lesson{position:absolute;inset:0;background:#000;color:#f5f7fa;font-family:MiSans,sans-serif}.frame{position:absolute;inset:0}.kicker{position:absolute;left:120px;right:120px;top:48px;display:flex;justify-content:space-between;color:#8d98a5}.title{position:absolute;left:120px;right:120px;top:104px;text-align:center}.art{position:absolute;left:150px;right:150px;top:300px;height:430px;display:flex;flex-direction:column;justify-content:center;gap:34px}.src{position:absolute;left:120px;right:120px;bottom:174px;text-align:center;color:#7f8a96}.row{display:flex;align-items:center;justify-content:center;gap:28px}.card{padding:38px 44px;background:#10151c;border:1px solid #27303b;border-radius:28px;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.24)}.card .caption{margin-top:12px}.h2{font-size:46px}.big{font-size:104px;font-weight:700;line-height:1;color:#ffc175;font-variant-numeric:tabular-nums}.metric{min-width:340px;text-align:center}.metric .caption{margin-top:24px}.arrow{font-size:64px;color:#ffc175}.accent{color:#ffc175}.good{color:#85e7af}.center{text-align:center}.bars{display:flex;flex-direction:column;gap:46px}.bar-row{display:grid;grid-template-columns:300px 1fr 300px;align-items:center;gap:28px}.track{height:52px;background:#151c25;border-radius:26px;overflow:hidden}.fill{height:100%;border-radius:26px}.fill.first{background:#ffc175}.fill.second{background:#78a6c9}.bar-row .big{text-align:right;font-size:88px}.static{font-size:88px;color:#a9c5dc}.cold-title{position:absolute;left:120px;right:120px;top:92px;text-align:center}.cold-title .h1{font-size:64px}.cold-stage{position:absolute;left:0;right:0;top:280px;height:430px}.answer{position:absolute;width:650px;height:310px;padding:36px;background:#10151c;border:1px solid #34404d;border-radius:28px}.answer.a1{left:210px}.answer.a2{left:1060px}.answer .h2{font-size:42px}.answer .caption{margin-top:26px}.win{position:absolute;left:36px;right:36px;bottom:32px;color:#ffc175;font-size:46px;font-weight:650}.cold-question{position:absolute;left:180px;right:180px;top:742px;text-align:center;color:#ffc175}.order-note{position:absolute;left:120px;right:120px;top:208px;text-align:center;color:#9eabb8}
  </style>`;
}
function coldOpen() {
  const stage = document.getElementById('lesson');
  stage.innerHTML = style() + `<div class="cold-title h1">${text('日本商务礼仪题', 'Japanese business etiquette', 'h1')}</div><div class="order-note caption">${text('MT-Bench · question 159', 'MT-Bench · question 159', 'caption')}</div><div class="cold-stage" id="pair"><div class="answer a1" id="a1">${text('回答一<br>问候、层级、时间', 'Answer 1<br>Greetings, hierarchy, time', 'h2')}<div class="win" id="win1">${text('回答一胜', 'Answer 1 wins', 'h2')}</div></div><div class="answer a2" id="a2">${text('回答二<br>鞠躬、名片、守时', 'Answer 2<br>Bowing, cards, punctuality', 'h2')}<div class="win" id="win2">${text('回答二胜', 'Answer 2 wins', 'h2')}</div></div></div><div class="cold-question" id="cold-question">${text('裁判为何改判？', 'Same answers, different winner?', 'h1')}</div>`;
  EDU.i18n();
  EDU.in('#pair', EDU.t('l01', 0.12));
  EDU.out('.cold-title', EDU.t('l02', 0.02), {d: 0.2});
  EDU.in('#win1', EDU.t('l02', 0.28));
  EDU.out('#win1', EDU.t('l03', 0.02), {d: 0.2});
  EDU.tl.to('#a1', {x: 850, duration: 0.85, ease: 'power3.inOut'}, EDU.t('l03', 0.08));
  EDU.tl.to('#a2', {x: -850, duration: 0.85, ease: 'power3.inOut'}, EDU.t('l03', 0.08));
  EDU.in('#win2', EDU.t('l03', 0.62));
  EDU.out('#win2', EDU.t('l04', 0.02), {d: 0.2});
  EDU.in('#cold-question', EDU.t('l04', 0.18));
}
function generic(section) {
  const stage = document.getElementById('lesson');
  stage.innerHTML = style();
  const start = section === 2 ? 5 : section === 3 ? 8 : section === 4 ? 12 : section === 5 ? 16 : section === 6 ? 20 : 25;
  const end = section === 7 ? 26 : start + (section === 2 ? 2 : section === 6 ? 4 : 3);
  for (let n = start; n <= end; n++) {
    const cue = `l${String(n).padStart(2, '0')}`;
    const frame = document.createElement('div');
    frame.className = 'frame';
    frame.innerHTML = `<div class="kicker eyebrow"><div>LLM AS A JUDGE</div><div>${T('双顺序审计', 'DUAL-ORDER AUDIT')}</div></div><div class="title">${text(...titles[n], 'h1')}</div><div class="art">${body(n)}</div>${sources[n] ? `<div class="src micro">${sources[n]}</div>` : ''}`;
    stage.appendChild(frame);
    EDU.i18n();
    EDU.in(frame, EDU.t(cue), {d: 0.35, y: 12});
    frame.querySelectorAll('.beat').forEach((el, i, all) => EDU.in(el, EDU.t(cue, 0.08 + i * 0.35 / Math.max(all.length, 1)), {d: 0.42}));
    frame.querySelectorAll('[data-count]').forEach(el => EDU.count(el, EDU.t(cue, 0.3), Number(el.dataset.count), 0.9, v => Number(v).toLocaleString('en-US', {minimumFractionDigits: Number(el.dataset.decimals), maximumFractionDigits: Number(el.dataset.decimals)}) + el.dataset.suffix));
    if (n < end) EDU.out(frame, EDU.end(cue), {d: 0.22});
  }
}
function lesson(section) {
  if (section === 1) coldOpen();
  else generic(section);
}
