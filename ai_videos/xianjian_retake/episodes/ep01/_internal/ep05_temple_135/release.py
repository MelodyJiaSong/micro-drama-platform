"""Publish two candidate links in the existing episode, keep every prior route and generation binding intact."""
from build import *
from datetime import datetime,timezone
import os,csv
NAVPATH=W/'_internal/review_navigation.json'
def index_bytes(z,n,data):
 meta=zipfile.ZipInfo(n,(2026,12,30,12,0,0));meta.compress_type=zipfile.ZIP_DEFLATED if Path(n).suffix.lower() in ['.md','.cs','.json','.csv','.txt','.shader','.asset','.meta','.bytes']else zipfile.ZIP_STORED
 z.writestr(meta,data,compresslevel=2)
def csv_memory(rows):
 mem=io.StringIO(newline='');w=csv.writer(mem);w.writerows(rows)
 return mem.getvalue().encode('utf-8-sig')
def jsonbytes(obj):return json.dumps(obj,ensure_ascii=False,indent=2).encode('utf8')
def zip_sources(path):
 data=get(path/'preview.json')
 source=data['seedance']
 temp=HERE/(path.name+'-'+PACKZIP)
 target=path/PACKZIP
 entries=[];mapping={}
 sheet=[['镜号','镜名','剪入起帧（从1计）','剪入末帧','生成秒数','顺序','标签','用途','文件','原件','SHA-256']]
 with zipfile.ZipFile(temp,'w',allowZip64=True) as z:
  for i,(g,it)in enumerate(zip(source['groups'],data['items'],strict=True)):
   base=f"{i+1:02d}_{g['id']}/"
   script=Path(g['promptPath']).read_bytes()
   assert hashlib.sha256(script).hexdigest()==g['promptSha256']
   index_bytes(z,base+'prompt.txt',script)
   mapping[base+'prompt.txt']=g['promptSha256']
   names=[]
   for n,f in enumerate(g['inputs'],1):
    fname=f"{n:02d}_{f['tag']}/{f['name']}"
    raw=Path(f['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==f['sha256']and len(raw)==f['bytes']
    index_bytes(z,base+fname,raw);mapping[base+fname]=f['sha256']
    entry=dict(ordinal=n,relativePath=fname,**f);names.append(entry)
    sheet.append([g['id'],g['title'],round(it['t']*24)+1,round(it['end']*24),g['seconds'],n,f['tag'],f['role'],base+fname,f['path'],f['sha256']])
   index_bytes(z,base+'inputs.json',jsonbytes(dict(id=g['id'],title=g['title'],seconds=g['seconds'],model=source['model'],format=source['format'],
    edit=dict(startFrame=round(it['t']*24)+1,endFrame=round(it['end']*24)),prompt='prompt.txt',promptSha256=g['promptSha256'],inputs=names,
    cast=g['shots'][0]['characterPackages'],staging=g['shots'][0]['staging'],script=g['promptSpec'],validation=data['validation'][i]['checks'],readyForGeneration=False)))
  index_bytes(z,'逐镜文件.csv',csv_memory(sheet))
  msg=['# 仙剑奇侠传　EP05 · '+TITLE[path],'',f"本包供审看，含 {len(source['groups'])} 组共 {len(sheet)-1} 项拟用原件。未获出片授权。",'',
   '每个目录对应一镜。目录里的 prompt.txt 是与预览页逐字一致的完整提示词。按编号查看图片、视频和声样，标签按媒体类型分别计数。inputs.json 包含秒数、起止帧、表演、对白、走位、原始路径与摘要。根目录逐镜文件.csv 可以跨镜筛选。','',
   '传剑为 S6 · st5，对应原作 S58。全长 30.00 秒，一条轨迹，720 帧。彩色联演、实机对照、旧故事板和连播混音均留在审看端。白模动作只定机位、身体与道具节拍。声样只指示音色。','',
   '## 当前检查结果','',*['- '+s for s in data['notes'][1]['items']],*['- '+s for s in data['notes'][2]['items']],'',
   '剪辑 SHA-256　'+data['sha256']]
  index_bytes(z,'先读我.md',('\n'.join(msg)+'\n').encode('utf8'))
 with zipfile.ZipFile(temp)as z:
  assert not z.testzip()
  for name,h in mapping.items():assert hashlib.sha256(z.read(name)).hexdigest()==h
 temp.replace(target)
 return dict(file=target.name,bytes=target.stat().st_size,sha256=digest(target),inputs=len(sheet)-1)
def editor_marks(raw,points):
 # Export the same pause frames as the browser. This changes only the selector, never capture or poses.
 marks=','.join(str(e['inspectFrame']) for e in points)
 labels=','.join(json.dumps(f"{e['inspectFrame']}  {e['cue']}",ensure_ascii=False)for e in points)
 body=raw.decode('utf-8-sig')
 for key,row in [('Mark',marks),('Label',labels)]:
  body,number=re.subn(r' ('+key+r')=\{[^\n]*\};',lambda m:' '+key+'={'+row+'};',body)
  assert number==1
 return body.encode('utf8')
def unity():
 dest=FOCUS/UNITYZIP;tmp=HERE/UNITYZIP;project='Temple/'
 with zipfile.ZipFile(tmp,'w',allowZip64=True)as z:
  source=get(Z/'sources.json')
  names=[]
  for f in sorted((U/'Assets').rglob('*')):
   if not f.is_file() or f.suffix.lower()not in ['.cs','.shader','.bytes','.meta']:continue
   name=f.relative_to(U).as_posix()
   names.append(name)
   raw=f.read_bytes()
   if name=='Assets/Editor/LessonReview.cs':
    raw=editor_marks(raw,inspect_points())
   index_bytes(z,project+name,raw)
  for f in ['ProjectSettings/ProjectVersion.txt','ProjectSettings/ProjectSettings.asset','ProjectSettings/QualitySettings.asset','Packages/manifest.json','Packages/packages-lock.json']:
   if (U/f).is_file():index_bytes(z,project+f,(U/f).read_bytes())
  for f in [SHOT/n for n in ['camera.csv','steel.csv','keyframes.json','clearance.json','survey.json','unity.json','export.json']]+[Z/'timing.json',Z/'sources.json']:
   index_bytes(z,'对照数据/'+f.name,f.read_bytes())
  anchors=inspect_points()
  index_bytes(z,'实机与联演时刻.csv',csv_memory([['原片变化号','原片毫秒','相对毫秒','暂停帧（1–720）','时间最近帧','暂停偏移毫秒','动作帧（30 Hz）','画面']] + [[e['capture'],e['ms'],e['localMs'],e['inspectFrame'],e['frame'],e['inspectDeltaMs'],e['rig'],e['cue']] for e in anchors]))
  intro="""# 山神庙 · 御剑术

这是 EP05 中传剑一镜的本地排演工程，尚待动作确认。无需联网生成媒体。用 Unity Hub 打开 Temple 目录。使用 Unity 6000.7.1f1，内置渲染管线，Windows 版以 Direct3D 11 验证。

## 在编辑器中看

1. 完成导入后保持编辑模式，在顶栏 EP05 菜单选择“御剑术 · S58”。
2. 点击“载入山神庙与二人联演”。请在这份独立工程中操作，载入时会先询问是否保存当前有修改的场景。
3. 拖动帧号、按左右方向键或在下拉框选择实机关键点。“看白模”切换同机位无装饰动作。倍速只影响编辑器观看，导出恒定每秒 24 帧。
4. 面板的焦距与机位偏移用于试构图。关闭窗口释放临时网格。要修改真实导出，编辑下列脚本后重新导出，保留旧版对照。

## 源文件

- Assets/Production/TempleRig.cs 控制相机、月下光线和逍遥的反应。内部局部坐标以道士落脚点为原点，X 指向北，Y 向上，Z 向西，单位米。
- Assets/Production/Anteroom.cs 控制跨下石台、口令、起跳与收势。Assets/C6/Performance.cs 和 Lesson.cs 控制道士动作与兵刃。逍遥的身体、衣摆和四肢用 Assets/C1 的模型。
- Assets/Resources/lesson.bytes 是 720 个严格递增的小端 float32 动作时刻。其值以角色工程的 30 Hz 帧号计。对照数据里的 timing.json 记录原片变化号、镜内时间和本版帧号。
- 实机与联演时刻.csv 区分时间最近帧和实际暂停帧。F527 手与葫芦分开、F549 发髻上方出现剑身，两个暂停点各后移一帧便于看清，连续动作时钟未变。
- 同目录 temple.bytes 来自 m11 山神庙模型的近景网格。裁掉远处和视野外的部分，贴图随包提供。hill.bytes 用于另外两条山路动作。完整环境和人物原工程保持原状。
- Assets/Editor/Capture.cs 的 TempleProduction.Capture.Boot 供编辑器批量导出。环境变量 S58_MODE 可设为 color、white、both 或 support。S58_OUT 指输出目录，S58_SIZE 为宽度，完整演示使用 1920。Unity 批处理需保留图形设备。

## 核对

- 一镜为 30 秒。对照数据里的 camera.csv 与 steel.csv 保存连续相机、剑尖和握点。CSV 第一行数据是第 1 帧，批渲染图号从 0000 起。camera.csv 机位按东、北、高记录。steel.csv 中的 gX、gZ、gY 分别是角色局部的北、西、高。
- 取材时钟 11.190 到 41.190 秒，原片在演示两端有淡黑。联演全程同镜，起势退镜和晨光变化属于改编。右手接剑，左手饮酒，十六剑先上收，空天后才出现二十个落点。没有复用被退回的旧剪辑。
- 工程不含实机录像、混音或任何生成凭证。影片声画请看管理应用内的有声故事板。
"""
  index_bytes(z,'打开工程.md',intro.encode('utf8'))
  assert set(['Assets/Editor/LessonReview.cs','Assets/Resources/temple.bytes','Assets/Resources/hill.bytes','Assets/Production/TempleRig.cs']).issubset(names)
 with zipfile.ZipFile(tmp)as z:
  assert not z.testzip()
  for s in source['stage']:
   assert hashlib.sha256(z.read(project+'Assets/Resources/'+s['asset'])).hexdigest()==s['bytesSha']
 tmp.replace(dest)
 shutil.copyfile(dest,V/UNITYZIP)
 assert digest(dest)==digest(V/UNITYZIP)
 return dict(file=dest.name,bytes=dest.stat().st_size,sha256=digest(dest))
def publish():
 entries={V:'s53-s60',FOCUS:'s58-s58'}
 for path in entries:
  data=get(path/'preview.json')
  assert data['sha256']==sha(CUTS[path])
  assert all((path/x['file']).stat().st_size>0 for x in data['downloads'])
 before=NAVPATH.read_bytes();current=json.loads(before.decode('utf-8-sig'));original=deepcopy(current)
 assert current['episode']==E.as_posix()
 expected=[dict(id=key,path=path.as_posix(),part='ep05',title=TITLE[path],audio=False) for path,key in entries.items()]
 nav=current['scenePreviews'];pos=next(i for i,v in enumerate(nav) if v['id']=='s53-s66'and v['part']=='ep05')
 for k,row in enumerate(expected):
  found=next((x for x in nav if row['id']==x['id']or row['path']==x['path']),None)
  if found:assert found==row,(found,row)
  else:nav.insert(pos+k+1,row)
 assert len(set(x['id']for x in nav))==len(nav) and len({x['path']for x in nav})==len(nav)
 if current!=original:
  # Avoid reformatting unrelated work in this frequently edited navigation file.
  bom=b'\xef\xbb\xbf'if before.startswith(b'\xef\xbb\xbf')else b''
  newline='\r\n'if b'\r\n'in before else '\n'
  source=before.decode('utf-8-sig')
  m=re.search(r'(?m)^([ \t]*)"scenePreviews"\s*:\s*(?=\[)',source);assert m
  old,stop=json.JSONDecoder().raw_decode(source,m.end())
  assert old==original['scenePreviews']
  render=json.dumps(nav,ensure_ascii=False,indent=2).replace('\n',newline+m.group(1))
  after=bom+(source[:m.end()]+render+source[stop:]).encode()
  assert json.loads(after)==current
  token=hashlib.sha256(before).hexdigest()[:12]
  (A/f'nav_before_{token}.json').write_bytes(before)
  tmp=NAVPATH.with_suffix('.135.tmp')
  tmp.write_bytes(after)
  assert NAVPATH.read_bytes()==before,'Navigation changed during registration, re-read and try again.'
  tmp.replace(NAVPATH)
 for path in entries:print(TITLE[path],HOST+BASE+path.as_posix())
if __name__=='__main__':
 if 'archives'in sys.argv:
  bundles=unity()
  for dest in [FOCUS,V]:
   report=[bundles,zip_sources(dest)];put(dest/'_internal/archives.json',report);print(dest.name,report,flush=True)
 if 'publish'in sys.argv:publish()
