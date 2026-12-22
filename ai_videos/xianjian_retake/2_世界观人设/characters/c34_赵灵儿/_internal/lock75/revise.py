from boards import *
def redo(j,edit):
 k=f'b{j:02}';task=w/(k+'.png');newkey=k+'_r2'
 if task.exists():return
 attempt=w/'attempts'/(k+'_0.log')
 if not attempt.is_file() or attempt.stat().st_size<300:attempt=w/(k+'.log')
 raw=attempt.read_text(encoding='utf8',errors='ignore')
 tid=re.search('thread_id.{1,10}?([a-f0-9-]{36})',raw)[1]
 audit=(chars/'_internal/request_log.md').read_text(encoding='utf8')
 hits=list((Path.home()/'.codex/generated_images'/tid).glob('**/*.png'))
 assert tid in audit and 'failed' in raw and '429' in raw and not hits
 ids=[json.loads(t) for t in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'lock75' in t and k+'.png' in t]
 assert ids and all(t['event']!='request'or any(t['request_id']==v['request_id'] and v['event']!='request' for v in ids)for t in ids)
 if not edit:edit='按以下四个不同镜头拍清动作起落，双髻、白色珠花和宝蓝过膝比甲须一致。保持摄影机水平，边缘干净。'
 note=dict(originalAuditIds=list(dict.fromkeys(t['request_id'] for t in ids)),thread=tid,failed='HTTP 429',outputs=hits,revised=newkey,reason=edit)
 print(j,note,flush=True)
 if 'check' in sys.argv:return
 save(w/(newkey+'.json'),note)
 prompt=(w/(k+'.txt')).read_text(encoding='utf8')+'\n'+edit
 make(newkey,prompt)
 if (w/(newkey+'.png')).is_file():promote(w/(newkey+'.png'),task)
if __name__=='__main__':
 edits={4:'神殿里，高窗透过冷光照亮脸，第二格逍遥正从跪姿站起。房间内右侧暗红色床幔、蓝色窗纸，两人初次单独相处，三步之隔。',5:'姑娘先是认真等回答，到最后终于明白他想走。四个画面情绪递进，眼泪只留在最后一格的下眼睑上。右后方暗红床幔，木格窗透出幽蓝月色。',8:'灵儿衣着齐整，日光照亮客栈。第一格麻布开口在肩部以下，女子面部清晰。第二格女子扶地坐起。第三格剑刃朝向门口。第四格两人近景互望。'}
 for k in sys.argv[1:]:
  if k.isdigit():redo(int(k),edits.get(int(k)))
