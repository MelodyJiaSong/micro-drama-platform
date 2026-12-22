from cases import *
from copy import deepcopy
S={n:read(cat/(n+'.json'))for n in ['definitions','admission','common_review','workspace','replays']}
changes=[]
for k in keys:
 guide=build(k)
 f=stage/k
 d=S['definitions'][k]
 sample=next(t for t in S['admission']['cases']if t['dataset']==k)
 w=next(t for t in S['workspace']['datasets'] if t['id']==k)
 profile=S['common_review'][k]
 d.update(label=guide['title'],version='3')
 w.update(name=d['label'],version='3',description=guide['problem'])
 w['cases'][0].update(name=d['label'],input=guide['task'])
 if k=='asset-origin':
  sample['locator']='按引用文件的内容指纹，对照许可用途与实际用途。'
  d.update(scope='对已明确限定用途的图片，检查实际上传角色是否得到授权',problem='只有空间用途的参考被送进人物外貌栏。',expectation='仅核对实际提交项的用途，不限制内部审片画面的人物与表情。',criterion='每张被引用图片的用途必须包含在该图已许可的用途集合中。',positive='审片图不上传，独立定妆照和调度图按各自许可引用',negative='将只获空间授权的调度图用作外貌参考',boundary='没有调度图不扣分，不根据画风猜测授权。')
  profile.update(invariant='图片进入生成包时所用的身份须符合该图事先获准的用途。',contexts=['直播布景图只授权机位摆放，不能用作主持人定妆','家具白模只授权空间尺寸，不能用作成品材质'],allowed='同一份资产获得多种用途许可时，任一许可用途均应放行。')
 else:
  sample['locator']='比对上传目录所有文件与审片原图、已登记缩略图的内容摘要。'
  d.update(scope='检查实际上传目录能否排除明确限定为内部审片的文件与已登记副本',problem='审片缩略图改名后成为上传附件。',expectation='真人审片图可以展示，生成包须与仅限审看的材料互斥。',criterion='上传文件摘要与仅供审片的原图和登记版本摘要的交集须为空。',positive='保留完整审片材料，只发送独立定妆照',negative='把登记过的预览缩图改名为服装附件后上传',boundary='只识别登记过的内容，不将其他相似画面推定为副本。')
  profile.update(invariant='明确限定内部使用的文件及登记副本不能进入外发包。',contexts=['广告审片所用模特表演缩图不得外发','工程保密样品的预览文件不得进入公开图册'],allowed='内部审看可以保留完整图片，明确获准的生成文件可以上传。')
 row={**sample,**d,'policy':read(cat/'scoring.json')['pair']}
 files=verify_pack(f,True);verify_guide(f,row,files)
 sample['seal']=row['seal']=seal(row,binding(w,w['cases'][0],{g['id']:g for g in S['workspace']['graders']}),files)
 validate_fields(row);profile['version_digest']=digest([row,None])
 S['replays'][k]=replay(f,row,files); print(k,S['replays'][k]['observations'],flush=True)
 changes.append((k,digest(profile)))
source=app/'libs/infrastructure/readers/case_admission__reader.py'
txt=source.read_text('utf8')
for k,h in changes:
 txt,count=re.subn('("'+k+'": ")[a-f0-9]{64}"',r'\g<1>'+h+'"',txt);assert count==1
for k,data in S.items():save(stage/(k+'.json'),data)
put(stage/source.name,txt)
if 'publish' not in sys.argv:quit()
old=stage/'backup';old.mkdir(exist_ok=True)
for k in keys:
 target=root/PACKS/k
 if not (old/k).exists():target.rename(old/k)
 if not target.exists():shutil.copytree(stage/k,target)
for k,data in S.items():
 path=cat/(k+'.json')
 if not (old/path.name).exists():copy(path,old/path.name)
 save(path,data)
if not (old/source.name).exists():copy(source,old/source.name)
put(source,txt)

