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
  z.write(H/'track.json','track.json');z.write(H/'contact.json','_internal/contact.json')
  z.write(H/'linktest.py','_internal/linktest.py')
  z.write(H/'reopen.py','_internal/reopen.py')
  z.write(H/'reopen.json','_internal/reopen.json')
  z.write(H/'linktest.json','_internal/linktest.json')
  z.write(H/'check.json','_internal/check.json')
  for code in ['export.py','main.vert','main.frag','raster.py']:z.write(H/code,code)
  z.write(H/'opt.py','opt.py');z.write(H/'movie.py','movie.py')
  z.write(H/'sound.json','_internal/sound.json')
  lines=['# 荷叶水阵 · 双层预演','', '同一套 95 个摄影机、24 帧时间线和布景。review.mp4 是剪好的审看版。paired.mp4 左边是审看层，右边是同帧走位层。','',
  '## 怎样使用','', '打开 full.blend，时间线上的标记负责切换机位。移动人物、叶片、机关或道具时选「00 • 控制与摄影机」内对应的上级控制对象，需同步修改的部分都跟随这个对象。修改机位直接编辑对应摄影机。需要持久修改时给动画控制对象插入关键帧。','',
  '「01 • 电影预演」里是角色、材质和布景细节。「02 • 位置参考」里是简化版。两者都由同一套控制对象驱动。要查看简化版，在大纲视图启用显示器和相机筛选，关闭 01 的显示和渲染，开启 02。改为实体着色、平直照明、物体颜色。','',
  '只调整审看层的纹理、发丝或表情时，位置层会保留几何形状。若编辑模型网格、父子关系、尺寸或支持面，需要重新检查接触和遮挡。已经导出的 PNG、视频与校准记录不会自行改写。','',
  '播放器采用从 Blender 工程导出的三维网格和逐帧变换，通过实时光栅渲染。水面反射、色调与阴影为预演效果。使用下面的 Blender 原生渲染命令时材质和灯光表现会有差别。在 Windows 终端切到解压目录，在本机 Blender 5.2 及支持 OptiX 的设备上分别运行以下命令，每次用新的输出目录，避免跳过原有帧。','',
  '```powershell','blender --factory-startup -b full.blend -P movie.py -- cine_new 1 4943','blender --factory-startup -b full.blend -P movie.py -- geo_new 1 4943','```','',
  '## 拍摄资料','', '每个镜头目录的 prompt.txt 与 upload 文件夹一一对应。只有 upload 内的文件列入拟上传清单。简化动画用于比较，实际位置参考只选其中指定的一帧。没有提交生成。','',
  '## 审看范围','', '从出林、试叶、寻六像、回头辨路，直到升桥后走入桃林。沿用有声剪辑的时间，换水道与路程保留跳切。角色是三维替身，表情、手指和衣料动力学没有精修。','',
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
 data=assets()
 if not read(H/'sound.json').get('lines'):
  data['tagline']='第 29–34 镜先审摘取、收好和认路的反应。新增三句暂以字幕标时，配音未到。原有台词和音乐保留。'
  data['title']+=' · 台词走位审看'
 for r,it in zip(shots,data['items']):
  put(pp(r['mid']),Path(it['image']))
 review=put(H/'review.mp4',U/('review_'+sha(H/'review.mp4')[:12]+'.mp4'))
 paired=put(H/'paired.mp4',F/('paired_'+sha(H/'paired.mp4')[:12]+'.mp4'))
 data['seedance']['cutSha256']=sha(review);ver=sha(paired)[:12]
 data.update(video=review.as_posix(),sha256=sha(review),editVersion=ver,pairedPreview=dict(path=paired.as_posix(),sha256=sha(paired),cutSha256=sha(review)))
 data['navigation']=[dict(label=label,href='/episode-preview?path='+U.as_posix()+'&v='+ver+'&scene='+scene+'&shot='+shot)for label,scene,shot in [('摘雪莲子','s34','st30'),('认出空莲蓬','s34','st36'),('试踩荷叶','s34','st3'),('白玉观音','s36','st1'),('最后一锤','s37','st4'),('机关升桥','s37','st27'),('走入桃林','s38','st1')]]+data['navigation']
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
 new=dict(id='s35-s38',title='荷叶水阵 · 雪莲子 · 完整 95 镜',part='ep03',path=U.as_posix(),audio=False)
 if new not in orig:
  assert all(it['id']!=new['id'] and new['path']!=it['path']for it in orig)
  pos=s.index('ep03_lotus_full118',s.index('"scenePreviews"'));start=list(re.finditer(r'^    \{\r?$',s[:pos],re.M))[-1].start()
  ins='    '+json.dumps(new,ensure_ascii=False,indent=2).replace('\n','\n    ')+',\n'
  after=s[:start]+(ins.replace('\n','\r\n')if '\r\n'in s else ins)+s[start:]
  assert [t for t in json.loads(after)['scenePreviews'] if t!=new]==orig
  tmp=path.with_suffix('.p119');tmp.write_bytes(after.encode());assert raw==path.read_bytes();tmp.replace(path)
 print('nav',read(path)['scenePreviews'].index(new))
if __name__=='__main__':
 if 'nav'not in sys.argv:prepare()
 if 'offline'not in sys.argv:nav()