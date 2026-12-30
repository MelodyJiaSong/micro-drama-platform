import hashlib
import json
import sys
from pathlib import Path

topic=Path(__file__).resolve().parents[2]
work=topic/'_internal/finish267'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
delivery=read(work/'delivery.json')
selected=delivery['files']['zh']
assert hashlib.sha256((topic/selected['file']).read_bytes()).hexdigest()==selected['sha256']
acceptance={'followup':int(sys.argv[1]),'user_exact_words':'好的，就这样了','video_sha256':selected['sha256'],'scope':'用户在新版试听确认请求后接受当前finish267中文版本，用于手动发布；不冒记逐项独立音画QC或全片连续观看通过。','published':False}
write(work/'user_acceptance.json',acceptance)
delivery.update(user_acceptance=acceptance,listening_review='user_accepted_current_version',known_audio_issue='用户已接受本轮V04音色/读音与配乐修订；既有未逐项回听的ASR疑点及连续音画审查历史如实保留。')
write(work/'delivery.json',delivery)
status=read(topic/'production_status.json')
status.update(active_followup=None,stage='finish267_user_accepted_manual_publish_ready',next='用户从抖音发布页下载已确认视频、双比例封面及文案，手动上传；尚未上传或发布。')
status['finish267_delivery']=delivery
if int(sys.argv[1]) not in status['related_followups']:status['related_followups'].append(int(sys.argv[1]))
write(topic/'production_status.json',status)
preview_path=topic/'previews/finish267_zh/preview.json'
preview=read(preview_path)
preview.update(title='探索 · 胃 t21 · 用户确认中文版本267',status='finish267_user_accepted_manual_publish_ready')
preview['notes'].append({'title':'用户确认','items':['用户原话：“好的，就这样了”。接受当前中文版本用于手动发布；视频文件未重新生成或改变。','独立静态检查、机检与用户接受分别留档；未将未完成的连续动态/逐项回听检查改成通过。']})
write(preview_path,preview)
pending=work/'listening_pending.md'
text=pending.read_text(encoding='utf-8')
text += '\n## 后续用户确认\n\n用户随后回复“好的，就这样了”，接受当前finish267用于手动发布。本页上述“尚未收到回答”是确认前的历史状态，以 `user_acceptance.json` 为当前用户选择凭证；没有篡改既有QC结论。\n'
pending.write_text(text,encoding='utf-8')
print(selected['sha256'])
