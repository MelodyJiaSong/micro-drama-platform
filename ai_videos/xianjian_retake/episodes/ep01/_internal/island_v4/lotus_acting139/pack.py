from inventory import *
from itertools import groupby
import shutil
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
from tools import scene_review as sr
reg=e/'_internal/reference_use.json'
ver=read(u/'verified.json')
q=p/'ep03_lotus_take139'
q.mkdir(exist_ok=True)
if (q/'preview.json').exists():assert read(q/'preview.json')['sha256']==ver['sha256']
old115=read(p/'ep03_lotus_take115/preview.json')
g115={g['id']:g for g in old115['seedance']['groups']}
gh={g['id']:g for g in cgs}
reload115={14:15,15:16,23:23,24:24,25:26,26:27,34:44,35:45,37:46,44:57,45:58,46:59,47:60,48:61}
def canonical(g):
 return '\n'.join([g['prefix'],*[t['text']for t in g['shots']],g['suffix']]).encode('utf8')
def history():
 linked=[];index=[];source_of_insert=R[49]['sourceGroup']
 # Camera evidence stays with the original shot. A reused picture is linked once, never uploaded twice.
 for gid,rr in groupby(rows,lambda r:cgrp[49]['id'] if r['prior']==49 else r['group']):
  block=list(rr);rev='115'if block[0]['prior']in reload115 else '134B'
  assert all((r['prior']in reload115)==(rev=='115')for r in block)
  group=copy.deepcopy((g115 if rev=='115'else gh)[gid])
  base=group['shots'];mapped=[reload115.get(r['prior'],r['prior'])for r in block]
  ids=[s['item']for s in base];assert set(mapped)<=set(ids)
  assert canonical(group)==Path(group['promptPath']).read_bytes()
  assert sha(group['promptPath'])==group['promptSha256']
  chunks=[];pts=[0]+[ids.index(x)for x in mapped[1:]]+[len(ids)]
  for j,(r,sid)in enumerate(zip(block,mapped)):
   chosen=copy.deepcopy(base[ids.index(sid)])
   parts=base[pts[j]:pts[j+1]]
   chosen.update(item=r['index'],text='\n'.join(seg['text']for seg in parts))
   if r['prior']==12:
    prior_step=base[ids.index(11)]['staging']['changes']['青年']
    assert prior_step=='沿青叶登上台面'and prior_step in chosen['text']
    chosen['staging']['changes']['青年']=prior_step
    chosen['editorialNote']='由末次青叶抬脚切到脚踩石砖。沿用原提示词中的登台动作，原先俯拍已剪掉。'
   if r['prior']==49:
    assert source_of_insert=='M046' and sid==49 and gid=='S36-G04-3'
    chosen.update(editorialNote='此处原条的方块画面已弃用。实际画面另取 M046 石裙崩落的局部。此处展示旧机位，不得作为新参考。',sourceGroup=source_of_insert,sourceFrames=r['frames'],pictureFromArchive=False)
    group['title']='ST28 已借镜 M046，原 ST28 画面未用 · '+group['title']
    items[r['index']-1].update(pictureSource=dict(id=source_of_insert,source=r['source'],frames=r['frames'],referenceUse='preview-only'),badge='借镜 M046 · 原 ST28 画面未用')
   if r['prior']==22:
    chosen['editorialNote']='本镜前 28 帧裁入 M023R133 石像。人物入画的 31 帧取 134B 的第 1108 至 1138 帧，保留当时的比例修正。'
    items[r['index']-1].update(scaleInsert=dict(frames=[1108,1139],sourceCut=cur['sha256'],referenceUse='preview-only'),badge='石像局部 · 接已调比例的入画')
   if 'prop' in r:
    items[r['index']-1]['petalInsert']={'sourceGroup':'S34-G02-2','frame':72,'referenceUse':'preview-only'}
   if r['prior']==37:
    chosen['editorialNote']='座铭 52 帧后接回 S36-G01-1 中逍遥抬眼的 34 帧。'
   if r['prior']==36:
    chosen['editorialNote']='从白像摇上去，在台词后半段接 S36-G01-2 锤头垂下的 16 帧。'
   if r['prior']==46:
    chosen['editorialNote']='使用本条第 133 至 155 帧，手上破天锤取自本剧 P12 定稿图，按右手位置合成。未生成。'
   if r['prior']==60:
    chosen['editorialNote']='取本条第 146 至 179 帧跨上石台。白光与亮砖特写沿用 134B，金光留待下一镜。'
   if r['prior']==57:
    chosen['editorialNote']='反应与水面取自本组。插入 S36-G01-2 的后四字，再接抬眼。'
    items[r['index']-1]['recalledDetail']=dict(sourceGroup='S36-G01-2',frames=[14,50],referenceUse='preview-only')
   if r['prior']==59:
    # Preserve the exact old prompt. The crossing itself occurs off screen.
    assert '继续乘叶返回' in chosen['text']
    chosen['staging']['changes']['青年']='继续乘叶返回'
    chosen['editorialNote']='省略回程，从认出线索的眼神直接切到曾经到过的方砖台。'
   chosen['sourceItems']=[seg['item']for seg in parts]
   chosen['sourceIndex']=sid
   chunks.append(chosen)
   index.append(dict(id=gid,revision=rev,item=r['index'],key=items[r['index']-1]['key'],selected=sid,fullTextSegments=chosen['sourceItems'],staging=chosen['staging']['view']))
  group['shots']=chunks
  assert canonical(group)==Path(group['promptPath']).read_bytes()
  assert all(sha(t['path'])==t['sha256']and Path(t['path']).stat().st_size==t['bytes']for t in group['inputs'])
  group['archiveOnly']=True
  group['title']='历史原条 · '+group['title']
  linked.append(group)
 assert len(set(g['id']for g in linked))==len(linked)
 assert [r['item']for r in index]==list(range(1,len(rows)+1))
 write(u/'prompt_map.json',index)
 return linked
gs=history()
base='http://127.0.0.1:8766'
def path(name,h,sound=False):return '/episode-preview?path='+name.as_posix()+('&audio=1'if sound else '')+'&v='+h[:12]
def url(n):
 o=items[R[n]['index']-1];return full+'&scene='+o['chapter']+'&shot='+o['shot']
full=base+path(q,ver['sha256']);listen=base+path(q,ver['audioSha256'],True);old=base+path(ref,cur['sha256'])
links=dict(full=full,audio=listen,old=old,episode=base+sr.Episode(d.name,e.name).url,points={str(n):url(n)for n in R},prior={str(n):location(n)for n in range(1,71)})
def copyfile(f,dst,sha1):
 if not dst.is_file():shutil.copyfile(f,dst)
 assert sha(dst)==sha1==sha(f)
 return dst.as_posix()
z=copy.deepcopy(cur)
mov=copyfile(u/'review139.mp4',q/f"video_{ver['sha256'][:12]}.mp4",ver['sha256'])
aud=copyfile(u/'listen.m4a',q/f"audio_{ver['audioSha256'][:12]}.m4a",ver['audioSha256'])
for j,obj in enumerate(items,1):
 im=u/'stills'/f'still{j:03}.jpg'
 assert im.exists()
 obj.update(image=im.as_posix())
z.update(items=items,title='第 3 集 · 荷叶水阵 · 试剪 139',tagline=f'换叶、停锤与过桥 · {len(items)} 镜 · 720p · 仅供审看，未锁片',duration=total/24,video=mov,sha256=ver['sha256'],editVersion=ver['sha256'][:12],referenceUse='preview-only')
for c in z['chapters']:c['t']=next(x['t']for x in items if x['chapter']==c['id'])
z['seedance'].update(groups=gs,cutSha256=ver['sha256'],visualUsage={},archiveOnly=True)
z['navigation']=[dict(label=t,href=s[len(base):]) for t,s in [('看试叶',url(13)),('看停锤',url(32)),('看最后一击',url(54)),('对照 134B',old),('同版有声分镜',listen)]]
z['notes']=[dict(title='这次怎么剪',items=['在 134B 上改剪。保留原有七处对白和六尊石武士，删去的莲子支线没有放回。','试叶换用蹲下和靴尖试探的原条，迈步时以原场景的空台为背景。同一片白花瓣跟着叶心移动。第一尊先见石像，逍遥登台时沿用已调过比例和抬头动作的画面。认出菩萨之前只留模糊白影，举锤停住，见到座下石刻，抬眼看清白像才把锤子放下。','第三锤切到受力处。第四尊去掉重复远景。跨叶时接回右手里的破天锤。第五尊 ST28 画面用 M046 第 22 至 37 帧的石裙崩落局部，原 ST28 只保留机位记录，再看锤柄的裂纹。最后一尊倒下，柱子和荷叶换成后镜的雾湖。路没有出现，闪回座铭「回头是岸」，等逍遥抬眼再见阵心。乘叶返回的路程有省略，登台时可见他迈下铜叶。进桃林先俯身读字，听见响动后再看远桥。','没有新增视频生成。桥面、俯拍、水面和换叶时的动作仍待审。历史素材缺少开箱取符段。独立审查记录另见本集复盘，未锁片。']),dict(title='历史资料 · 只供查证',items=['下方逐组保留历史提交时的提示词和原件。部分原条拍到本版未采用的动作，原文按档案保留。请以本版时间轴为准。','历史机位图、对照、试听和试剪均只用于审看，严禁作为新出片参考。本页没有新一批上传方案或出片授权。'])]
assert not any(v in json.dumps([items,z['chapters'],gs],ensure_ascii=False)for v in ['雪莲子','莲蓬','婶婶，等我回来'])
assert all(t['end']==t2['t']for t,t2 in zip(items,items[1:]))and items[-1]['end']==total/24
if __name__=='__main__':print(len(gs),sum(len(g['inputs'])for g in gs),'originals',len(items),full)
