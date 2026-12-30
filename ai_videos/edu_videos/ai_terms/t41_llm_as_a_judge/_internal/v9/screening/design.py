from pathlib import Path
import re
old=Path('../../v8/screening')
for f in ['manage.py','check.py','test_manage.py','maptest.py','verify_release.py','guide.py','screen.py','player.html','art.js']:
 s=(old/f).read_text('utf8').replace('8849','8850').replace('judge-v8','judge-v9').replace('V8','V9').replace('谁来阅卷','换序实验').replace('range(40)','range(34)').replace('39,last+1','33,last+1').replace("+' / 40'","+' / 34'").replace('0,8,16,24,32,39','0,2,10,18,26,33').replace('0,7,8,21,35,39','0,1,2,10,18,26,33').replace('24,31,32,40','24,30,32,34')
 if f=='player.html':
  s=s.replace('ESSAYS','A   /   B').replace('100<tspan font-size="42"> 万</tspan>','A ⇄ B').replace('每天的作业','赢家会变吗？').replace('font-size="92"','font-size="72"')
 if f=='art.js':
  s=re.sub('function stack.*?function exchange','function exchange',s,flags=re.S)
  s=re.sub(r'(?m)^ case [2-7]:.*\n','',s)
  s=s.replace('答卷','摘要').replace('老师保留一组摘要','固定同一组回答').replace('老师|人工参照','专家|人工参照').replace('老师','专家').replace('百万篇作文','百万次请求').replace('阅卷流程','评分流程').replace('裁判究竟在奖励什么？','先排除裁判变化，再判断回答是否进步').replace('关键事实错误不能靠文笔加分抵消','客服对话还需检查帮助度与同理心').replace('render(s.k)','render(s.src)').replace('shortTitles[s.k]','shortTitles[s.src]').replace('concise[s.k]','concise[s.src]').replace('谁评裁判？','只换位置，赢家变了').replace('题目、原表、摘要、版本一并保存','固定题目、原表和模型版本')
  s=s.replace('u-.57','u-.46').replace('u-.623','u-.49')
 if f=='guide.py':
  s=s.replace("自动初筛',1","自动初筛',33").replace("答卷、评分细则、阅卷模型、结构化反馈',6","模型输出、评分细则和结构化反馈',11").replace("准确性',7","准确性',12").replace("机器偏差',17","机器偏差',8").replace('百万篇作文是说明规模的假设，','').replace('答卷','摘要').replace(' for start,label,k in items:', ' for start,label,k in items:\n  k=k-6 if k>=8 else k')
 if f=='art.js':s=re.sub(r'<span class=.ink. data-at=..69.>(.*?)</span>',r'\1',s)
 Path(f).write_text(s,'utf8')
