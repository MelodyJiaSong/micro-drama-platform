from cut import *
from tools.audience_check import run
import re
page=read(release/'preview.json')
web=read(pkg/'webcheck.json')
assert sha(release/'s1_v4.mp4')==web['video_sha256']==page['sha256']==read(pkg/'qc.json')['sha']
assert len(web['points'])==36 and web['played_to_end'] and web['errors']==[]
board=read(pkg/'board.json')['shots']
assert len(board)==36
for s,m in zip(board,page['items']):
 assert (s['start'],s['end'],s['shot'],s['preview_frame'])==(m['t'],m['end'],m['shot'],m['image'])
 assert not s['generation_references'] and s['reference_use']=='review_only'
 assert (repo/s['preview_frame']).is_file()
for fn in ('review_navigation','continuity'):
 d=read(show/'2_世界观人设/_internal'/(fn+'.json'))
 assert [x['path'] for x in d['scenePreviews'] if x['id']=='s1']==[rel(release)]
 assert [x['path'] for x in d['sceneCuts'] if x['id']=='s1']==[rel(ep/'previews/s1_cut_v8')]
link='[第一场 · 木头剑 · 追逐版 v4，02:04]('+web['url']+')'
def insert(f,anchor,text,before=False):
 data=f.read_bytes()
 s=data.decode('utf8')
 if web['url'] in s:return
 end='\r\n' if '\r\n' in s else '\n'
 assert anchor in s
 delta=(text+'\n\n' if before else '\n\n'+text).replace('\n',end)
 out=s.replace(anchor,delta+anchor if before else anchor+delta,1)
 tmp=f.with_suffix('.s1.tmp')
 tmp.write_bytes(out.encode('utf8'))
 assert f.read_bytes()==data
 tmp.replace(f)
insert(show/'README.md','## EP01 · 三更之约 · 调度版 v3','## EP01 · 第一场单独审看\n\n'+link+'。新剪辑只更新了第一场。整集预览保留调度版 v3。',True)
insert(ep/'README.md','## 当前分集审看',link+'。本次只看第一场。下表中的整集预览仍用前一版。')
insert(ep/'scenes/s1/decisions.md','## 观众',link+"""

一开始跟逍遥一起享受飞行，等他回头，才认出有人在追。紫光打碎岩壁，洞口成为脱身的去路。弯后的岩缝截住飞剑，靴底却冲了出去。留半拍看清他的指尖仍够不到剑柄，再让紫袖和喊声把梦切回卧房。

这场让他先拿床脚找借口。婶婶手里始终是锅铲，逍遥撑着床沿站起来。她瞥向柜边的木剑，转头却帮他掸掉木屑。等他最后肯蹲下推木楔，观众已经知道她说的哪件事他听进去了。

### 早期调度方案（保留对照）

旧稿里放铲、拿剑的动作已撤。""")
insert(ep/'decisions/filming.md','## 叙事与机位','## S1 单场改剪 · 2026-12-21\n\n'+link+"""

00:19 从追兵、回望切到同框的山壁和洞口。00:30 用岩缝、眼神、火星、离剑和落空分清力的方向。00:55 从木楔切到起身动作，接双人视线和柜旁木剑。旧剪辑中拾剑的画面退出本场。

本次使用 6 幅审看插图与现有动态画面。观众复核后，起身插图收至 17 帧，补回动态抬身、两人对视。起身后换到另一侧机位仍稍快。下一轮动态拍摄应连拍撑床到站稳，并拍清木楔卡入床脚的结果。以上镜头安排只适用于此版。

逐镜说明和待拍动作收在本版预览资料中。整集预览、原拍摄资料包和重拍精剪 v8 保持原状。""",True)
issues=run(show,'ep01','filming')
unrelated=[x for x in issues if re.search(r'/scenes/s(?:[7-9]|[1-3]\d|4[0-7])/decisions\.md',str(x).replace('\\','/'))]
problems=[s for s in issues if s not in unrelated]
print('scope EP01 S1',problems[:3],'outside',len(unrelated))
save(pkg/'scope.json',dict(scope='ep01/s1',current=problems,outside_scope=unrelated))
assert not problems
rd=show/'_internal/reviews/ep01_20261221-094137_cut_r1'
index=rd/'materials/index.md'
if not index.exists():
 index.write_text('# S1 · 木头剑 · 追逐版 v4\n\n'+link+'\n\n只做预览。首轮盲看与第二轮接点复核由同一位独立观众完成。此处不代填正式剪辑审查单。\n\n'+
 '文件 SHA256 为 '+web['video_sha256']+'。复看后仅补齐视频色彩标记，逐帧解码及音频包已对照。\n\n'+
 '\n'.join('- ['+name+']('+Path(os.path.relpath(pkg/name,index.parent)).as_posix()+')' for name in ('board.json','edl.json','audience_first.json','audience.json','qc.json','webcheck.json'))+'\n',encoding='utf8')

