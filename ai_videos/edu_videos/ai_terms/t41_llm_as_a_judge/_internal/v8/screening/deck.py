from pathlib import Path
import json,re
old=Path('../../v7/screening')
lines=Path('slides.txt').read_text('utf8').splitlines()
extra={int(s.split(' ',1)[0]):s.split(' ',1)[1] for s in lines}
s=Path('opening.js').read_text('utf8')+'\nfunction exchange()'+(old/'lesson.js').read_text('utf8').split('function exchange()')[1]
s=s.replace('请打开「我的订单」查看','冲突率为 82.5%').replace('查不到就联系人工','仅限这一组模型').replace('兜底完整','限定范围').replace('投票','投票')
for k,v in extra.items():
 s=re.sub('(?m)^ case '+str(k)+':.*$',lambda _:f' case {k}:{v};break',s)
Path('lesson.js').write_text(s,'utf8')
a=(old/'compact.js').read_text('utf8').splitlines()
a[3:4]=["null,","null,"]
simple=['','AI 做得好不好？','几百万条回答','百万篇作文','人工评审','让 AI 评 AI','阅卷流程','客服回复','谁评裁判？','请模型读表','同数异义','四档评分','文笔能抵错吗？','单评与对评','赢了就合格吗？','结构化报告','专家盲评']
short=json.loads(a[0].split('=')[1].replace("'",'"'))
short[:17]=simple
short[40]='谁来评裁判？'
a[0]='const shortTitles='+json.dumps(short,ensure_ascii=False)
mapping={4:'c|评审人 A|论据充分吗？/评审人 B|文笔精彩吗？',5:'c|生成模型|回答/裁判模型|评价',6:'r|1|答卷/2|细则/3|裁判/4|分数、依据、建议',7:'r|1|准确性/2|帮助度/3|同理心',8:'r|AB|A 赢/BA|B 赢',9:'r|裁判|ChatGPT/对手|Vicuna 与 ChatGPT/冲突|66 ÷ 80',10:'c|甲|!82.5% 判错!/乙|~82.5% 改判~',11:'r|1|概念错误/2|只给趋势/3|冲突率/4|加限定',12:'r|事实|错误/完整性|欠缺/表达|流畅',13:'c|等级|几分？/偏好|哪份好？',15:'r|引文|判错/表头|冲突率/判定|概念错误',16:'r|标注|盲评仲裁/开发|改细则/验收|按论文隔离',25:'c|句号|没有作答/前置检查|无效',28:'r|原文|判错/表头|冲突率/结果|概念错误',33:'c|数值|66 ÷ 80/语义|66 次什么？',34:'c|原结论|这组模型/范围扩大|所有模型',37:'r|1|术语/2|例子/3|语气',40:'c|老师|人工参照/模型|双向评分'}
for i in [1,2,3]:a[i+1]='null,'
for i,v in mapping.items():a[i+1]=json.dumps([v[0],v[2:],''],ensure_ascii=False)+(',' if i<40 else ']')
a[19]=a[19].replace('兜底','范围')
brief='\n'.join(a)
Path('compact.js').write_text(brief,'utf8')
common=(old/'art.js').read_text('utf8').split('function trace(')[0]
Path('art.js').write_text(common+s+'\n'+brief,'utf8')
