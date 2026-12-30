from core import *
import re
from metadata import assets
from urllib.parse import quote
def bundle(data):
 # Keep actual inputs distinct from cinema-only stills, editorial notes and project files.
 zfile=U/'full.zip'
 with zipfile.ZipFile(zfile.with_suffix('.tmp'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1)as z:
  z.write(U/'full.blend','full.blend');z.write(H/'review.mp4','review.mp4')
  z.write(U/'comparison.jpg','comparison.jpg')
  z.write(H/'paired.mp4','paired.mp4')
  z.write(F/'angles.csv','angles.csv')
  z.write(F/'calibration.json','_internal/calibration.json')
  z.write(H/'masters/index.json','_internal/master-cameras.json')
  z.write(H/'track.json','track.json');z.write(H/'contact.json','_internal/contact.json')
  z.write(H/'linktest.py','_internal/linktest.py')
  z.write(H/'reopen.py','_internal/reopen.py')
  z.write(H/'reopen.json','_internal/reopen.json')
  z.write(H/'linktest.json','_internal/linktest.json')
  z.write(H/'check.json','_internal/check.json')
  for code in ['export.py','pulse.json','main.vert','main.frag','raster.py']:z.write(H/code,code)
  z.write(H/'opt.py','opt.py');z.write(H/'movie.py','movie.py')
  z.write(H/'fracture.json','_internal/fracture.json')
  z.write(H/'sound.json','_internal/sound.json')
  lines=['# 荷叶水阵 · 双层预演','', '同一套 80 个摄影机、24 帧时间线和布景。review.mp4 是剪好的审看版。paired.mp4 左边是审看层，右边是同帧走位层。','',
  '## 怎样使用','', '打开 full.blend，时间线上的标记负责切换机位。移动人物、叶片、机关或道具时选「00 • 控制与摄影机」内对应的上级控制对象，需同步修改的部分都跟随这个对象。修改机位直接编辑对应摄影机。需要持久修改时给动画控制对象插入关键帧。','',
  '「01 • 电影预演」里是角色、材质和布景细节。「02 • 位置参考」里是简化版。两者都由同一套控制对象驱动。要查看简化版，在大纲视图启用显示器和相机筛选，关闭 01 的显示和渲染，开启 02。改为实体着色、平直照明、物体颜色。','',
  '只调整审看层的纹理、发丝或表情时，位置层会保留几何形状。若编辑模型网格、父子关系、尺寸或支持面，需要重新检查接触和遮挡。已经导出的 PNG、视频与校准记录不会自行改写。','',
  '播放器采用从 Blender 工程导出的三维网格和逐帧变换，通过实时光栅渲染。水面反射、色调与阴影为预演效果。使用下面的 Blender 原生渲染命令时材质和灯光表现会有差别。在 Windows 终端切到解压目录，在本机 Blender 5.2 及支持 OptiX 的设备上分别运行以下命令，每次用新的输出目录，避免跳过原有帧。','',
  '```powershell','blender --factory-startup -b full.blend -P movie.py -- cine_new 1 4147','blender --factory-startup -b full.blend -P movie.py -- geo_new 1 4147','```','',
  '## 拍摄资料','', '每个镜头目录的 prompt.txt 与 upload 文件夹一一对应。只有 upload 内的文件列入拟上传清单。简化动画用于比较，实际位置参考只选其中指定的一帧。没有提交生成。','',
  '## 审看范围','', '从出林、试叶、寻六像、循光踏阵，直到升桥后走入桃林。沿用有声剪辑的时间，换水道与路程保留跳切。角色是三维替身，表情、手指和衣料动力学没有精修。','',
  '## 机位索引','', '|秒|镜号|原片镜号|参考帧|','|---|---|---|---|']
  for g,r,q in zip(data['seedance']['groups'],shots,data['items']):
   d=g['id']+'_'+r['key']
   z.write(g['promptPath'],d+'/prompt.txt')
   for f in g['inputs']:z.write(f['path'],d+'/upload/'+Path(f['path']).name)
   lines.append(f"|{q['t']:.2f}|{d}|{q['title']}|{r['mid']}|")
  lines.insert(2,data['tagline'])
  z.writestr('README.md','\n'.join(lines)+'\n')
 zfile.with_suffix('.tmp').replace(zfile)
 with zipfile.ZipFile(zfile) as z:assert not z.testzip()
 return zfile
def prepare():
 data=read(H/'metadata.json')
 assert read(H/'check.json')['master']==sha(H/'review.mp4') and read(H/'check.json')['paired']==sha(H/'paired.mp4')
 assert sha(U/'full.blend')==sha(H/'full.blend')==read(H/'linktest.json')['layout']
 assert len(data['items'])==80 and len(data['seedance']['groups'])==80
 combined={i['key']:Path(g['promptPath']).read_text('utf8') for i,g in zip(data['items'],data['seedance']['groups'])}
 assert not any(f's36_st{k}'in combined for k in (7,8,9))
 assert not any(t in ''.join(v for k,v in combined.items() if k.startswith(('s36_','s37_'))) for t in ['莲子','婶婶','病榻','藏符青叶','叶下抽','回去？'])
 for a,b in [('s36_st6','是菩萨！可不能砸。')]:
  assert b in combined[a] and '@音频1'in combined[a]
 assert '柱顶' in combined['s36_st33'] and '箱底' in combined['s36_st35']
 assert '红块为锤头' not in combined['s36_st35']
 assert not read(H/'bridge-asr.json')['actual_transcription']['text'].strip()
 allstory=json.dumps([data['items'],data['chapters'],combined],ensure_ascii=False)
 forbidden=['回头是岸','苦海无涯','认出白衣','通路自然会出现','断裂的破天锤','断柄','木裂声','断锤','锤柄跟着折断','把锤留在这里','进来时那座石台','看到台座上有字']
 assert not [w for w in forbidden if w in allstory], [w for w in forbidden if w in allstory]
 assert not set(['s36_st3','s37_st6','s37_st7','s37_st15','s37_st16','s37_st17','s37_st19','s37_st20']).intersection(combined)
 assert '整把破天锤' in combined['s37_st4'] and '碎铁' in combined['s37_st5']
 assert '白光' in combined['s37_st12'] and '压实' in combined['s37_st27']
 broken=read(H.parent/'lotus_guanyin121/metadata.json')['seedance']['groups'][65]['inputs'][-1]['sha256']
 assert broken not in [x['sha256'] for g in data['seedance']['groups']for x in g['inputs']]
 assert len(read(H/'fracture.json')['bits'])==28
 assert len(read(H/'contact.json'))==6
 
 if read(H/'sound.json')['subtitles']:
  missing=read(H/'sound.json')['subtitles']
  data['tagline']='出林至桃林，80 镜。'+ '、'.join([label for idx,label in [(0,'摘莲'),(2,'观音台')]if idx in missing])+f'共 {len(missing)} 句配音未到，字幕暂标。第六锤后仅一格闪光，踩实后褐叶消隐，立柱升起。'
  data['title']+=' · 台词走位审看'
 for r,it in zip(shots,data['items']):
  put(pp(r['mid']),Path(it['image']))
 review=put(H/'review.mp4',U/('review_'+sha(H/'review.mp4')[:12]+'.mp4'))
 paired=put(H/'paired.mp4',F/('paired_'+sha(H/'paired.mp4')[:12]+'.mp4'))
 data['seedance']['cutSha256']=sha(review);ver=sha(paired)[:12]
 data.update(video=review.as_posix(),sha256=sha(review),editVersion=ver,pairedPreview=dict(path=paired.as_posix(),sha256=sha(paired),cutSha256=sha(review)))
 data['navigation']=[dict(label=label,href='/episode-preview?path='+U.as_posix()+'&v='+ver+'&scene='+scene+'&shot='+shot)for label,scene,shot in [('隔水绕行','s36','st16'),('取符','s36','st35'),('第六锤','s37','st4'),('远处亮砖','s37','st12'),('踩砖升桥','s37','st27'),('观音台','s36','st1'),('支路开箱','s36','st33'),('初踏暗砖','s34','st9'),('走入桃林','s38','st1')]]+[dict(label='实机 · 第六锤与踩砖',href='/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_lotus_game110&scene=s2&shot=st10')]+data['navigation']
 data.update(downloads=[dict(file='full.zip',label='下载 Blender 工程和逐镜资料')])
 sys.path.insert(0,str(Path('tools').resolve()))
 from preview_handoff import check
 print(check(data,spatial=True),flush=True)
 assert set(f['sha256']for g in data['seedance']['groups']for f in g['inputs']).isdisjoint({sha(paired),sha(review),sha(U/'comparison.jpg'),sha(U/'full.blend')})
 package=bundle(data)
 write(U/'preview.json',data)
 print('URL','http://127.0.0.1:8766/episode-preview?path='+U.as_posix()+'&v='+ver)
 print('review',review,package.stat().st_size)
def nav():
 path=D/'2_世界观人设/_internal/review_navigation.json'
 raw=path.read_bytes();s=raw.decode('utf8');orig=json.loads(s)['scenePreviews']
 if not (H/'navbefore.json').exists():(H/'navbefore.json').write_bytes(raw)
 new=dict(id='s35-s36',title='荷叶水阵 · 循光踏阵 · 绕行与踏亮砖 125',part='ep03',path=U.as_posix(),audio=False)
 if new not in orig:
  assert all(it['id']!=new['id'] and new['path']!=it['path']for it in orig)
  pos=s.index('ep03_lotus_verify124',s.index('"scenePreviews"'));start=list(re.finditer(r'^    \{\r?$',s[:pos],re.M))[-1].start()
  ins='    '+json.dumps(new,ensure_ascii=False,indent=2).replace('\n','\n    ')+',\n'
  after=s[:start]+(ins.replace('\n','\r\n')if '\r\n'in s else ins)+s[start:]
  assert [t for t in json.loads(after)['scenePreviews'] if t!=new]==orig
  tmp=path.with_suffix('.p125');tmp.write_bytes(after.encode());assert raw==path.read_bytes();tmp.replace(path)
 print('nav',read(path)['scenePreviews'].index(new))
if __name__=='__main__':
 if 'nav'not in sys.argv:prepare()
 if 'offline'not in sys.argv:nav()