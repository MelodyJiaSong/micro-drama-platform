from pathlib import Path
for f in ['player.html','screen.py','test_manage.py','verify_release.py','manage.py','guide.py','maptest.py','qa.py']:
 p=Path(f)
 s=p.read_text('utf8').replace('8848','8849').replace('judge-v7','judge-v8').replace('V7','V8').replace('超时之后，谁的回答能发？','谁来给 AI 打分？').replace('超时工单','谁来阅卷').replace('下单超时，<br>能再点一次吗？','谁来给 AI<br>打分？').replace('POST   ORDERS','ESSAYS').replace('3.0<tspan font-size="42"> s</tspan>','100<tspan font-size="42"> 万</tspan>').replace('TIMEOUT','每天的作业').replace('CASE 017','LECTURE').replace('课堂工单与示例评分均为模拟','示例摘要与评分为课堂模拟，实验数字见原始论文').replace('自动初筛\',5','自动初筛\',1').replace('开放任务的局限\',4','开放任务的局限\',10').replace('分开评价事实、完整性、指引和语气。指引按 1 至 4 档评分。','分开评价事实、完整性和表达。摘要按 1 至 4 档评分。').replace('建议重试或虚构权限必须拦截','将冲突率误写成错误率必须拦截').replace('权限记录','原始表格').replace('两条','两份')
 p.write_text(s,'utf8')
