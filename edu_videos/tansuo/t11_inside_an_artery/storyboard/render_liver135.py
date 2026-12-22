"""正常肝脏先行和他汀反馈的双语说明静帧；不渲染视频。"""
from pathlib import Path
import render_diagrams as r
SB=Path(__file__).resolve().parent

def row(b,y,labels,color):
 for x,label in zip([90,620,1150],labels):
  b.box(x,y,390,140,'',color)
  for i,line in enumerate(label.split('\n')):b.text(x+22,y+34+i*38,line,26,color)
 for x in [505,1035]:b.arrow(x,y+70,x+88,y+70,color)

if __name__=='__main__':
 for lang in ['zh','en']:
  en=lang=='en';pick=lambda zh,eng:eng if en else zh;r.OUT=SB/'diagrams/v10_2'/lang;r.OUT.mkdir(parents=True,exist_ok=True)
  b=r.Board('',pick('先看正常肝脏：LDL 从哪来，又到哪去','First: normal LDL production and uptake'),pick('先理解正常功能，再看怎样影响它','Understand normal function before changing it'),lang);b.sid='normal_liver'
  b.text(90,215,pick('来源','Source'),28,r.AMBER)
  row(b,265,[pick('肝脏释放 VLDL','Liver releases VLDL'),pick('血中发生代谢变化','Changes in the blood'),pick('一部分成为 LDL','Some becomes LDL')],r.AMBER)
  b.text(90,450,pick('回收','Uptake'),28,r.CYAN)
  row(b,500,[pick('血中的 LDL','LDL in the blood'),pick('结合肝细胞表面 LDLR','Binds to LDLR on\nliver cell surface'),pick('经内吞进入肝细胞','Taken into liver cells')],r.CYAN)
  b.text(90,720,pick('肝细胞的胆固醇：自身合成 + 从 LDL 摄取','Liver-cell cholesterol: synthesis + uptake from LDL'),30)
  b.text(90,805,pick('生理过程示意；肝脏是主要清除部位，但不是唯一部位。','Physiological concept; the liver is a major site of clearance, not the only one.'),23,r.MUTED);b.save()
  b=r.Board('',pick('再看他汀：改变合成，增加回收','Then: statins affect synthesis and increase uptake'),pick('药物先作用于肝细胞内的合成步骤','The drug first acts on synthesis inside liver cells'),lang);b.sid='statin_feedback'
  b.box(90,250,1440,150,'',r.AMBER)
  b.text(120,278,pick('他汀抑制 HMG-CoA 还原酶（肝细胞内）','Statin inhibits HMG-CoA reductase inside liver cells'),31,r.AMBER)
  b.text(120,334,pick('肝细胞合成的胆固醇减少','Liver cells make less cholesterol'),29)
  b.arrow(285,420,285,485,r.CYAN)
  row(b,520,[pick('触发原有反馈调节','Existing feedback\nresponds'),pick('细胞表面 LDLR 增加','More LDLR on the\ncell surface'),pick('从血中回收更多 LDL','More LDL taken\nout of the blood')],r.CYAN)
  b.text(90,745,pick('HMG-CoA 还原酶在细胞内；LDLR 在朝血液侧的细胞膜上。','HMG-CoA reductase is inside the cell; LDLR is on the blood-facing membrane.'),26)
  b.text(90,810,pick('机制示意；调节有时间过程，不代表固定数量或比例。','Conceptual mechanism; feedback takes time and is not a fixed numerical rule.'),23,r.MUTED);b.save()
 print('4 bilingual normal-liver/statin static cards; no video rendered')
