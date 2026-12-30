from core import *
import re
mf=H/'masters'; p=read(mf/'index.json')
digests={n:sha(mf/k['file'])for n,k in p['views'].items()}
assert len(set(digests.values()))==len(digests)==23
def bind(g,j,upload):
 n=p['shots'][str(j)]
 src=mf/p['views'][n]['file']
 files=[];tag=None
 for f in g['inputs']:
  name=f['name']
  if j==47 and name.startswith('石武士'):
   orig=Path(f['path']);assert orig.parent==upload
   archive=H/'retired'/g['id']/orig.name;archive.parent.mkdir(exist_ok=True,parents=True)
   assert not archive.exists() or sha(archive)==sha(orig)
   orig.replace(archive);tag=f['tag'];files.append(None)
   g['prefix']=g['prefix'].replace(name+tag,'场地主图'+tag).replace('深灰体是石武士，完整时高3.25米，少年站直高1.78米，六尊同一尺度。','零散深灰块只代表石屑，台上不再有完整的石像。')
   continue
  if name.startswith(('小叶妖','林道净','堤头浮','场景净','八角台')):
   orig=Path(f['path']);assert orig.parent==upload and orig.is_file()
   archive=H/'retired'/g['id']/orig.name
   archive.parent.mkdir(exist_ok=True,parents=True)
   assert not archive.exists() or sha(archive)==sha(orig)
   orig.replace(archive)
   if name=='小叶妖' or (j==77 and name.startswith('场景净')):
    g['prefix']=g['prefix'].replace('，'+name+f['tag'],'')
    continue
   tag=f['tag'];files.append(None)
   g['prefix']=g['prefix'].replace('八角台 · 只取造型'+tag,'场地主图'+tag).replace(name+tag,'场地主图'+tag)
  else:files.append(f)
 if tag is None:
  tag='@图片'+str(1+sum(f['kind']=='image'for f in files));files.insert(int(tag[3:])-1,None)
 tar=put(src,upload/('%02d_master.png'%int(tag[3:])))
 role='场景主图 · '+n+'，静态布景尺度、材质与水陆边界'
 files[files.index(None)]=dict(tag=tag,name='水阵主图 · '+n,kind='image',path=tar.as_posix(),sha256=sha(tar),width=960,height=540,role=role,bytes=tar.stat().st_size)
 g['inputs']=files
 g['space']['master']=dict(tag=tag,layoutSha256=p['views'][n]['layout'],anchors=list(p['anchors']),views=digests,view=n)
 g['prefix']=g['prefix'].replace('升桥后景图只参考石材和池岸。','').replace('景图只取美术，','').replace('，音频只定声线。','，音频只定声线。' if any(x['kind']=='audio'for x in files)else '。')
 g['prefix']+='\n'+tag+' 为同一布景的无人主图（'+n+'），只取固定景物的形制、尺度与边界。构图、遮挡与当前可见物以本镜@图片1和动作描述为准。按实拍材质还原，忽略预演的简化质感。'
 if j in (58,59,60):g['prefix']+='主图只定矮柱和箱体位置，箱盖及符纸按本镜状态。'
 if j<3:g['prefix']+='林中战斗已结束，地面只有枯叶，不再出现妖怪。'
 if 72<=j<=76:g['prefix']+='水中升起的柱列以本镜动作进度为准。'

