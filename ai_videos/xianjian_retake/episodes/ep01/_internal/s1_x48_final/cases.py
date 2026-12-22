from common_s import *
import inspect,zipfile
from tools import reference_use as ref,eval_case_bundle
app=root/'projects/ai_video_management'
sys.path.insert(0,str(app))
from libs.infrastructure.readers.case_admission__reader import SUITE,PACKS,verify_pack,verify_guide,validate_fields,digest,binding,seal,check_common_review
from apps.case_admission_job.replay import replay
cat=root/SUITE
stage=work/'eval'
def put(f,code):
 f.parent.mkdir(exist_ok=True,parents=True);f.write_text(code,encoding='utf8',newline='\n')
def copy(src,to):
 to.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src,to)
def runner(key):
 head='''"""Self-contained regression with verified local inputs only."""
from __future__ import annotations
from pathlib import Path
import hashlib, json
from functools import lru_cache
from PIL import Image

ROOT = Path(__file__).resolve().parent


def read(file):
    return json.loads(file.read_text(encoding="utf8"))


'''
 body='''def measure(folder):
    data = read(folder / 'input.json')
    catalog = {}
    for path, role in data['permissions'].items():
        catalog.setdefault(fingerprint(folder / path), set()).add(role)
    submitted = [(fingerprint(folder / 'pack' / item['file']), item['use']) for item in data['refs']]
    return accepts(catalog, submitted)
''' if key=='asset-origin' else '''def measure(folder):
    data = read(folder / 'input.json')
    excluded = {fingerprint(folder / item) for item in data['review']}
    files = [p for p in (folder / 'pack').rglob('*') if p.is_file()]
    return isolated(excluded, files)
'''
 return head+'\n\n'.join(inspect.getsource(fn)for fn in (ref._digest,ref.fingerprint,ref.accepts if key=='asset-origin' else ref.isolated))+'\n\n'+body+'''

if __name__ == '__main__':
    manifest = read(ROOT / 'manifest.json')
    for name, expected in manifest.items():
        file = ROOT / name
        if file.is_symlink() or not file.resolve().is_relative_to(ROOT) or fingerprint(file) != expected:
            raise SystemExit("Invalid material: " + name)
        if file.suffix.lower() in {'.png', '.jpg', '.webp'}:
            with Image.open(file) as img:
                img.verify()
    results = {side: measure(ROOT / side) for side in ('before', 'after')}
    print(json.dumps(results, sort_keys=True))
    if results != {'before': False, 'after': True}:
        raise SystemExit('Unexpected result')
'''
def build(key):
 origin=key=='asset-origin'
 f=stage/key; f.mkdir(parents=True,exist_ok=True)
 def attr(a,b):return a if origin else b
 title=attr('空间调度图误作人物定妆','仅供审看的分镜副本误入上传包')
 rule=attr('按授权用途核对每张实际引用的图片。审看图不参与表演约束。','核对上传文件是否包含仅供审看的原图或已登记缩略图。')
 problem=attr('导演同时看真人分镜和站位图。白、绿人偶只表示两人隔着柜台的位置。把站位图填进人物定妆一栏，会让简化外形参与人物外貌的生成。两张对照图完全相同，差别在指定用途。','同一张真人分镜在两边都供导演审看。负例还把播放器缩略图改名，放进了生成包。只看文件名或只比原图会漏检，见到真人就拒绝又会误伤合规预览。')
 expect=attr(['按受信清单核对实际图片内容及用途。真人分镜只用于审看，定妆图可用于身份，双人调度图只可用于位置。','普通对话不必附调度图。指定角色须与该图获准用途一致，换名无效。'],['两边都保留真人分镜和预览缩图，审核范围只限实际上传目录。','比对完整指纹，递归检查嵌套目录。命中原图或登记副本任一项即拒绝。'])
 limits=attr('只核对有明确用途登记的文件和结构化引用。人物、道具和空间是本例约定，其他项目可自行授权。颜色和是否出现真人不打分。','只覆盖已登记的原件与派生文件。未登记的任意缩放、裁切、重绘无法仅靠摘要识别。其他项目明确许可的分镜无需列入禁止集合。')
 negative=attr('白绿双人图被指定为人物定妆，使用身份超出许可。','上传目录内多出一份改名的播放器缩图，文件指纹与登记副本一致。')
 positive=attr('同一张白绿双人图只用于空间，真人定妆照仍用于人物。真人分镜仍可播放。','上传目录只含获准的独立定妆照，真人分镜原图和缩略图留在审片目录。')
 rubric=attr([('定妆与站位','逐张以文件内容查找授权，再核对生成引用的指定用途。每项必须一致。','两张中只有独立定妆图匹配，站位图被用于人物外貌。','独立定妆图用于身份，站位图用于空间，两张均匹配。'),('审片边界','仅检查实际引用，未获准生成的真人分镜不得参与生成。','真人分镜留在审片区。','同一真人分镜仍在审片区。')],[('原图与派生图','读取审片目录中明确登记的原图、播放器缩略图的完整指纹。','登记两份，缩略图与原图的指纹不同。','登记同两份。'),('实际上传文件','上传目录含子目录与禁止集合的交集应为空。','两份上传图中一份命中缩略图。','一份定妆照，零命中。')])
 guide=dict(id=key,title=title,task=rule,inputs=attr('输入为审片画面、白绿双人站位图、独立定妆照以及每幅图的许可用途和实际引用。','输入为仅供导演审看的林中分镜、其播放器缩略图，以及两组独立的生成资料。'),kind='pair',focus=attr('以 refs 中的 use 对照 permissions 及文件内容','审片目录 review 与实际上传目录 pack 的完整内容指纹'),problem=problem,expectations=expect,rubric=[dict(name=n,standard=s,before=b,after=a)for n,s,b,a in rubric],decision='在两个独立临时目录各执行一次。两次均拦下负例并放行正例才通过。缺件、指纹损坏或执行异常时无法评分。',limits=limits,negative=negative,positive=positive,images={},imageRole='comparison')
 case=dict(id=key,label=title,rule=rule,summary=problem,controls=2)
 face=pack(groups[0])/'upload/01_image1.jpg'
 photo=ep/'_internal/recast_X48'
 for side in ['before','after']:
  d=f/side; bad=side=='before'
  copy(face,d/'pack/portrait.jpg')
  refs=[dict(file='portrait.jpg',use='identity')]
  if origin:
   copy(face,d/'assets/face.jpg');copy(work/'layout/pair.png',d/'assets/space.png');copy(work/'layout/pair.png',d/'pack/second.png')
   copy(photo/'frames/f600.webp',d/'review/board.webp')
   refs.append(dict(file='second.png',use='identity'if bad else 'layout'))
   src='pack/second.png';data=dict(permissions={'assets/face.jpg':'identity','assets/space.png':'layout','review/board.webp':'review'})
   txt='图片一用于人物外貌，图片二'+('也用于人物外貌。'if bad else '仅表示二人相对位置。')
  else:
   copy(photo/'images/f600.png',d/'review/board.png');copy(photo/'frames/f600.webp',d/'review/player.webp')
   if bad:
    copy(d/'review/player.webp',d/'pack/extra/costume.webp');refs.append(dict(file='extra/costume.webp',use='costume'))
   src='pack/extra/costume.webp' if bad else 'review/player.webp'
   data=dict(review=['review/board.png','review/player.webp'])
   txt='人物只参考独立定妆照。'+('上传包附带另一张服装图。' if bad else '观众审片画面单独保存。')
  guide['images'][side]=side+'/'+src
  save(d/'input.json',dict(text=txt,refs=refs,frames=[],picture=src,**data))
  case[side]=dict(image=side+'/'+src,title='误用' if bad else '正确使用',prompt=txt,verdict='未通过'if bad else '通过',evidence=negative if bad else positive)
 save(f/'guide.json',guide);put(f/'run.py',runner(key));put(f/'requirements.txt','Pillow==12.3.0\n')
 files=sorted([p for p in f.rglob('*')if p.is_file() and p.name not in {'manifest.json','guide.json','case.json','fixture.zip','case.zip'}])
 case['files']=len(files)+1;save(f/'case.json',case)
 manifest={p.relative_to(f).as_posix():sha(p) for p in files+[f/'case.json']};save(f/'manifest.json',manifest)
 with zipfile.ZipFile(f/'fixture.zip','w') as z:
  for name in [*manifest,'manifest.json']:z.writestr(zipfile.ZipInfo(name),(f/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
 eval_case_bundle.package(f,False)
 return guide
keys=['asset-origin','board-disguise']
if __name__=='__main__':
 from viewer import ask
 guides=[build(k) for k in keys]
 brief='你是唯一独立评测验收员。只读下列两项的说明、独立脚本与输入。判断规则是否跨项目适用、是否错误禁止真人审片图、是否可重复，给出明确结论与必修问题，200字内。不调用工具。'+str(guides)
 for k in keys:
  brief+='\n'+runner(k)+str([read(stage/k/side/'input.json')for side in ['before','after']])
 ask('eval_review',brief,[stage/keys[0]/'before/pack/second.png',stage/keys[1]/'before/review/board.png'])

