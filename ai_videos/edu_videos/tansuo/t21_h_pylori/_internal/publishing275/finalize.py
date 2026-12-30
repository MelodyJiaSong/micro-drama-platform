import hashlib
import json
from pathlib import Path

TOPIC=Path(__file__).resolve().parents[2]
WORK=TOPIC/'_internal/publishing275'
ROOT=TOPIC.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
kit_path=TOPIC/'publishing/manual_en/package.json'
kit=read(kit_path);browser=read(WORK/'browser_verification.json')
cover_review=WORK/'cover_review.md'
independent=cover_review.exists()
if not independent:cover_review=WORK/'parent_cover_check.md'
report=cover_review.read_text(encoding='utf-8')
for asset in [kit['video'],*kit['covers']]:
    digest=hashlib.sha256((ROOT/asset['path']).read_bytes()).hexdigest()
    assert digest==asset['sha256']
    assert any(a['sha256']==digest for a in browser['assets'])
assert kit['covers'][1]['sha256'] in report
assert browser['page_errors']==[] and all(p['complete_clipboard_match'] for p in browser['platforms'])
assert kit['manual_only'] is True and kit['published'] is False
kit['verification']={'browser':'_internal/publishing275/browser_verification.json','cover_review':cover_review.relative_to(TOPIC).as_posix(),'cover_review_kind':'independent_static_review' if independent else 'parent_actual_visual_check; independent not completed','cover_review_sha256':hashlib.sha256(cover_review.read_bytes()).hexdigest(),'text':'_internal/publishing275/text_verification.json','listening_review_unchanged':True}
write(kit_path,kit)
delivery={'followup':275,'selection':kit['selection'],'page_url':kit['page_url'],'platforms':['youtube','tiktok'],'video':kit['video'],'covers':kit['covers'],'verification':kit['verification'],'manual_only':True,'published':False,'locked':False,'qc_record':kit['quality_record']}
write(WORK/'delivery.json',delivery)
status=read(TOPIC/'production_status.json')
status['publishing275'].update(page_url=kit['page_url'],verification=kit['verification'],stage='manual_assets_ready')
status.update(stage='english275_manual_publish_kit_ready',active_followup=None)
write(TOPIC/'production_status.json',status)
path=TOPIC.parent/'README.md';original=path.read_bytes();rows=original.decode('utf-8').splitlines()
indices=[i for i,row in enumerate(rows) if row.startswith('| t21 |')]
assert len(indices)==2
if not (WORK/'readme_t21_history.json').exists():
    write(WORK/'readme_t21_history.json',{'source':'ai_videos/edu_videos/tansuo/README.md','previous_sha256':hashlib.sha256(original).hexdigest(),'previous_t21_rows':[rows[i] for i in indices],'reason':'知识点地图恢复四列表格，制作状态只保留当前交付入口；历史细节保留于状态与follow-up。'})
rows[indices[0]]='| t21 | 幽门螺杆菌与胃病 | 胃不疼，为什么检测还是阳性？联合治疗和复查在做什么？ | 跟随林和凯进入胃黏膜：保护机制 → 定植与炎症 → 检测 → 联合治疗 → 复查 |'
rows[indices[1]]=('| t21 | `t21_h_pylori/` | 中文确认版finish267约5分54秒；英文v3约6分27秒。'
    '[中文抖音资料](http://127.0.0.1:5174/publish?path=ai_videos%2Fedu_videos%2Ftansuo%2Ft21_h_pylori&platform=douyin)、'
    '[英文YouTube / TikTok资料]('+kit['page_url']+')已备，含视频、分别构图的对应封面及文案。'
    '英文V17/V19的bismuth仍保留实际听辨疑点，未将静态/机检或用户选用冒记完整音画QC通过；未执行平台上传或发布。'
    '当前版本、选择凭据和完整历史见`production_status.json`及本期`_internal/`。 |')
assert path.read_bytes()==original,'README已被其他会话修改，须重读合并'
path.write_text('\n'.join(rows)+'\n',encoding='utf-8')
print(kit['page_url'])
