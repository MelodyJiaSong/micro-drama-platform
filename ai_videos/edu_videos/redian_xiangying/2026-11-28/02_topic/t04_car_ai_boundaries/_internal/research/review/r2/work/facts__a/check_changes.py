import hashlib,json
from pathlib import Path
p=Path('ai_videos/edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries')
r=p/'research/review'
a=json.loads((r/'r1/materials.json').read_text(encoding='utf-8'))
rules={
 'selection.json': [('"status": "selected"','"status": "selected_research_in_progress"')],
 'research/dossier.md': [('P16 的 SAE 原图说明 L2 仍需人持续监控','P05 的 L2 定义仍要求人持续参与'),('M03/M05','V02/V04')],
 'research/angles/03_evidence.md': [('M03/M05','V02/V04')],
 'research/angles/02_roles.md': [('P16 的 SAE 2021 原图（已下载 ZF 托管镜像，见 M11）说明：L2 持续辅助横向与纵向控制，人仍需持续监控；L3 在激活条件内执行驾驶任务，人须在系统要求时接管。P05 为 NHTSA 网页阅读摘记，仅作交叉阅读。','P05 官方定义中，L2 持续辅助横向与纵向控制，人仍需参与和监控；L3 在激活条件内执行驾驶任务，人须在系统要求时接管。')]
}
rows=[]
for rel,replacements in rules.items():
 raw=(p/rel).read_bytes()
 for new,old in replacements:raw=raw.replace(new.encode('utf-8'),old.encode('utf-8'))
 actual=hashlib.sha256(raw).hexdigest();expected=a[(p/rel).as_posix()]
 rows.append({'path':rel,'reverse_only_announced_changes_matches_r1':actual==expected,'reverse_sha256':actual,'r1_sha256':expected})
(r/'r2/work/facts__a/reverse_check.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(rows,ensure_ascii=False,indent=2))
