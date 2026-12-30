"""follow-up122：双语证据与说明静帧；不生成视频。"""
from pathlib import Path
import json
import render_diagrams as r

SB=Path(__file__).resolve().parent


def make(lang):
    r.OUT=SB/'diagrams/v10'/lang;r.OUT.mkdir(parents=True,exist_ok=True)
    en=lang=='en';pick=lambda zh,english:english if en else zh
    b=r.Board('V10',pick('LDL-C 测的是胆固醇浓度','LDL-C measures cholesterol concentration'),pick('一定体积的血液 · 数量仅示意','A fixed volume of blood · quantities are illustrative'),lang)
    b.box(90,240,640,380,'',r.MUTED)
    for (x,y),cargo in zip([(240,365),(480,365),(360,510)],[3,2,4]):
        b.draw.ellipse(((x-62)*r.SCALE,(y-62)*r.SCALE,(x+62)*r.SCALE,(y+62)*r.SCALE),outline=r.CYAN,width=3*r.SCALE)
        for dx,dy in [(-20,-15),(20,-15),(-20,20),(20,20)][:cargo]:b.dot(x+dx,y+dy,11)
    b.arrow(770,430,875,430);b.box(920,335,560,190,'',r.AMBER)
    b.text(952,390,pick('胆固醇浓度','Cholesterol concentration'),32,r.AMBER)
    b.text(100,695,pick('圆圈：LDL颗粒    金点：胆固醇载荷','Circles: LDL particles    Gold dots: cholesterol cargo'),28,r.CYAN)
    b.text(100,775,pick('测载荷的浓度，不是直接数颗粒。','Cargo concentration, rather than a direct particle count.'),29)
    b.save()
    b=r.Board('V21',pick('要看多高，也要看多久','How high, and for how long?'),pick('长期暴露的概念示意','A concept of long-term exposure'),lang)
    for x,title,body in [(110,pick('LDL 有多高','LDL concentration'),pick('血里的颗粒负担','Particle burden in blood')),(850,pick('持续了多久','Duration'),pick('看历次报告与个人情况','Past reports and individual history'))]:
        b.box(x,280,640,330,'',r.CYAN if x==110 else r.AMBER);b.text(x+30,340,title,43);b.text(x+30,440,body,29,r.MUTED)
    b.text(110,730,pick('不能只凭这两个数预测个人是否发病。','These two factors alone do not predict an individual outcome.'),29,r.MUTED);b.save()
    b=r.Board('V29',pick('降低 LDL：临床结局证据','Lowering LDL: clinical outcome evidence'),pick('研究摘要短摘录 · 不是个人疗效预测','Short abstract excerpts · not a personal prediction'),lang)
    cards=[(80,pick('CTT 2010 · 他汀试验','CTT 2010 · Statin trials'),'21067804',['Further reductions in LDL cholesterol','safely produce definite further reductions','in the incidence of heart attack']),
           (830,'IMPROVE-IT 2015','26039521',['ezetimibe resulted in incremental lowering','of LDL cholesterol levels and','improved cardiovascular outcomes'])]
    for x,title,pmid,quote in cards:
        b.box(x,245,680,440,'',r.AMBER);b.text(x+26,280,title,34,r.AMBER)
        for i,line in enumerate(quote):b.text(x+26,380+i*52,line,25)
        b.text(x+26,610,'PubMed: '+pmid,25,r.CYAN)
    b.text(95,745,pick('IMPROVE-IT研究的是在他汀基础上加用依折麦布。','IMPROVE-IT tested adding ezetimibe to statin therapy.'),27,r.MUTED)
    b.text(95,805,pick('原文出处随片提供；平均研究结果不能直接套到个人。','Sources accompany this video; average trial results are not individual forecasts.'),25,r.MUTED);b.save()
    b=r.Board('V33',pick('个人能获益多少，还要具体判断','Individual benefit needs individual assessment'),pick('研究平均结果与个人决策','Trial averages and personal decisions'),lang)
    b.text(100,300,pick('既往病史 · 年龄 · 家族史','Medical history · age · family history'),42,r.AMBER)
    b.text(100,430,pick('结合具体情况，与医生讨论','Discuss your circumstances with a doctor'),38)
    b.text(100,610,pick('不从研究平均数直接推算凯的结果。','A trial average does not predict Kai\'s outcome.'),30,r.MUTED);b.save()
    b=r.Board('V38',pick('科普与 AI 说明','Educational and AI disclosure'),pick('完整出处见随片资料','Full sources accompany this video'),lang)
    b.text(100,300,pick('本片为机制科普，不能替代个人诊疗。','Educational information, not a personal treatment plan.'),35)
    b.text(100,440,pick('画面与声音含 AI 生成内容；结构为示意。','AI-generated visuals and voices. Structures are illustrative.'),33,r.MUTED)
    b.save()


if __name__=='__main__':
    for language in ['zh','en']:make(language)
    print('Rendered ten bilingual static cards; no video generated.')
