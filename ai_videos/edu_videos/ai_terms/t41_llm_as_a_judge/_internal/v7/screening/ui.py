from pathlib import Path
import re
for f in ['manage.py','test_manage.py','verify_release.py','check.py','player.html']:
 p=Path(f)
 s=p.read_text('utf8').replace('atlas-v6','judge-v7').replace('Atlas.zip','Judge.zip').replace('8847','8848').replace("('atlas.html','lecture.m4a')","('atlas.html','lecture.m4a','map.html')").replace('range(72)','range(40)').replace("4,14,33,35,41,43,46,50,52,62,68,72","1,2,11,15,17,19,24,31,32,40").replace("32,40,48,56,64,71","32,39").replace("35,40,49,58,59,64,71","35,39")
 s=s.replace("['放行决策','评分规约','人工标注','评测流程','读懂误差','统计验收','偏差实验','系统防护','上线评审']","['超时工单','评分细则','偏差实验','校准与复核','系统架构']").replace('这位裁判能上岗吗？','超时之后，谁的回答能发？').replace('这位裁判<br>能上岗吗？','下单超时，<br>能再点一次吗？').replace('ATLAS　·　','CASE 017　·　').replace(" / 72'"," / 40'").replace('Math.min(71','Math.min(39').replace('自动判决覆盖率','POST   ORDERS').replace('92.5<tspan font-size="42">%</tspan>','3.0<tspan font-size="42"> s</tspan>').replace('准 确 率　？','TIMEOUT').replace('1046 1132','849 1132')
 s=s.replace('中文整集预览　/　AI 讲解','V7 · AI 配音　<a href="map.html" style="color:var(--g)">五集对照表 ↗</a>').replace('draw(0)\n</script>',"""draw(0)
const at=Number(new URLSearchParams(location.search).get('shot'))
if(at>=1&&at<=S.length){audio.addEventListener('loadedmetadata',()=>jump(S[at-1].start),{once:true});if(audio.readyState)jump(S[at-1].start)}
</script>""")
 p.write_text(s,'utf8')
p=Path('art.js')
p.write_text(p.read_text('utf8').split('function timeline')[0].split('function trace(')[0]+Path('lesson.js').read_text('utf8')+'\n'+Path('compact.js').read_text('utf8'),'utf8')
