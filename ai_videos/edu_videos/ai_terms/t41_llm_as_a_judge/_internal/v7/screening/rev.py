from pathlib import Path
import json
for c,d in json.load(open('oral12.json',encoding='utf8')).items():
 p=Path(c+'.txt')
 s=p.read_text('utf8')
 for i in d['必改']:
  if i['位置'] not in ['c1.8.4','c1.4.2','c1.4.3','c2.3.2','c2.8.2','c2.8.3','c2.4.标题']:s=s.replace(i['原文'],i['朋友说法'])
 s=s.replace('屏幕上这两类翻译和摘要指标，靠词串重合，很难单独判断这里的风险。','有些给翻译和摘要打分的办法，主要看两句话有多少字词一样。光看这个，能看出让人再点一次有多危险吗？').replace('一天十万条','假设一天十万条')
 p.write_text(s,'utf8')
