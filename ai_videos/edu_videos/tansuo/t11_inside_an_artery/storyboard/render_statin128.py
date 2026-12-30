"""他汀机制与安全说明的双语静态卡；不渲染视频。"""
from pathlib import Path
import render_diagrams as r

SB=Path(__file__).resolve().parent
CARDS={
'particles':{
'zh':('胆固醇 ≠ LDL 颗粒','主链与产生端要分开看',[
'他汀：肝细胞胆固醇合成减少',
'LDL 受体增加 → 从血里回收更多 LDL',
'肝脏释放 VLDL，其中一部分在血中转为 LDL',
'部分研究还观察到 VLDL 产生、分泌减少']),
'en':('Cholesterol is not an LDL particle','Clearance and production are different processes',[
'Statins reduce cholesterol synthesis in liver cells',
'More LDL receptors → more LDL cleared from blood',
'The liver releases VLDL; some becomes LDL in blood',
'Some studies also find lower VLDL production and release'])},
'effects':{
'zh':('可能出现哪些影响？','多数人可以耐受；不把症状一概归因于药物',[
'肌肉疼痛或无力：需评估，也可能有其他原因',
'肝酶可能升高：不等于已发生肝损伤',
'血糖可能升高，新发糖尿病风险小幅增加',
'把可能获益、不良反应和个人情况一起考虑']),
'en':('Possible effects to discuss','Most people tolerate statins; symptoms need assessment',[
'Muscle pain or weakness can have other causes too',
'Liver enzymes may rise; this is not always liver injury',
'Blood sugar may rise; new diabetes risk increases slightly',
'Weigh possible benefits and harms for the individual'])},
'plan':{
'zh':('不舒服时，有办法评估和调整','按个人情况安排；不是给凯开处方',[
'告诉医生正在用的药物与补充剂，核对相互作用',
'血脂、肝酶、血糖复查按个人情况安排',
'不明原因肌痛或无力：联系医生，必要时检查',
'医生可调整剂量、换药或考虑其他降脂药']),
'en':('Symptoms can be assessed and treatment adjusted','An individual plan, not a prescription for Kai',[
'Tell your doctor about medicines and supplements',
'Plan lipid, liver-enzyme and glucose checks individually',
'Report unexplained muscle pain or weakness',
'A doctor may adjust the dose, switch or use another medicine'])},
'urgent':{
'zh':('这些警号，需要尽快就医','严重肌肉损伤罕见；不要等症状全出现',[
'严重肌肉疼痛，或明显无力，或茶色尿',
'尽快就医，不要硬撑到下次常规复诊',
'后续用药与医生商量',
'不要自行长期停药后不再随访']),
'en':('Warning signs need prompt medical help','Serious muscle injury is rare; do not wait for all signs',[
'Severe muscle pain OR marked weakness OR tea-colored urine',
'Seek medical help promptly; do not push through symptoms',
'Discuss the treatment plan with your doctor',
'Do not stop treatment long-term without medical advice'])}
}

if __name__=='__main__':
 for lang in ['zh','en']:
  r.OUT=SB/'diagrams/v10_1'/lang;r.OUT.mkdir(parents=True,exist_ok=True)
  for ident,content in CARDS.items():
   title,subtitle,lines=content[lang];b=r.Board('',title,subtitle,lang);b.sid=ident
   for i,line in enumerate(lines):
    y=280+i*125;b.dot(105,y+20,7);b.text(140,y,line,30 if lang=='en' else 34,r.AMBER if i==0 else r.FG)
   b.text(100,820,'来源：说明书、CTT试验与指南；完整链接见随片资料' if lang=='zh' else 'Sources: labels, CTT trials and guidance; full links accompany this video',22,r.MUTED);b.save()
 print('8 bilingual statin static cards; no video rendered')
