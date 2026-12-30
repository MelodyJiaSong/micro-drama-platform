import argparse
import hashlib
import html
import json
import math
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t31_challenger_deep'
WORK = TOPIC / '_internal/production284'
REL = TOPIC.relative_to(ROOT).as_posix()
TITLES = [('海面下的目的地','Finding the destination'),('进入黑暗','Into the darkness'),('另一处的深海水母','A jellyfish from another dive'),('继续下潜','Going deeper'),('最深处的海床','At the deepest seafloor'),('回到阳光里','Back to the sunlight')]
VISUALS = {
 'R01':('assets/concepts/submersible_exterior_v1.png','马里亚纳海沟','Mariana Trench','海面','Sea surface','科学重建','Reconstruction'),
 'R02':('assets/concepts/bathymetry_points_v2.png','声呐测绘','Sonar mapping','已有调查资料','Earlier survey data','栅格采样示意 · 纵向放大3倍','Raster illustration · vertical scale ×3'),
 'R03':('assets/concepts/bathymetry_surface_v2.png','挑战者深渊区域','Challenger Deep region','测深地形','Bathymetric terrain','ETOPO 2022 · 纵向放大3倍','ETOPO 2022 · vertical scale ×3'),
 'R04':('assets/concepts/cabin_lin_kai_v1.png','出发','Departure','','','科学重建','Reconstruction'),
 'R05':('assets/concepts/ocean_visual_v2.png','开阔水体','Open water','上层海洋','Upper ocean','科学重建','Reconstruction'),
 'R06':('storyboard/keyframes/V03_v2.png','光线渐暗','Fading light','200–1000 m','200–1,000 m','光区示意','Light-zone illustration'),
 'R07':('storyboard/keyframes/V04_v1.png','灯笼鱼','Lanternfish','腹侧发光器','Light organs','中层生态重建','Midwater reconstruction'),
 'R08':('assets/concepts/lanternfish_below_v2.png','从下方观察','View from below','明暗对比','Light and shadow','中层生态示意','Midwater illustration'),
 'R09':('storyboard/keyframes/V09_v1.png','海雪','Marine snow','下沉颗粒','Sinking particles','科学重建','Reconstruction'),
 'R10':('assets/concepts/jelly_visual_v2.png','深海水母','Deep-sea jellyfish','Enigma海山 · 约3700 m','Enigma Seamount · ~3,700 m','他处记录重建','Reconstruction from another dive'),
 'R11':('assets/concepts/jelly_visual_v2.png','伸展的触手','Extended tentacles','','','他处记录重建','Reconstruction from another dive'),
 'R12':('assets/concepts/bathymetry_surface_v2.png','返回下潜路线','Back to the dive','区域地形','Regional terrain','ETOPO 2022 · 纵向放大3倍','ETOPO 2022 · vertical scale ×3'),
 'R13':('assets/concepts/cabin_lin_kai_v1.png','舱内与舱外','Inside and outside','耐压舱','Pressure hull','科学重建','Reconstruction'),
 'R14':('storyboard/keyframes/V07_diagram_v5.png','各个方向的水压','Pressure from all directions','','','示意','Illustration'),
 'R15':('storyboard/keyframes/V10_v1.png','狮子鱼','Snailfish','他处 · 约8000 m','Another site · ~8,000 m','诱饵调查记录重建','Baited survey reconstruction'),
 'R16':('storyboard/keyframes/V10_v1.png','鱼的下潜范围','How deep fish live','','','他处记录重建','Reconstruction from another dive'),
 'R17':('storyboard/keyframes/V12_v1.png','抵达挑战者深渊','Challenger Deep','约10.9 km','~10.9 km','科学重建','Reconstruction'),
 'R18':('assets/concepts/bathymetry_mesh_v2.png','近底测绘','Near-bottom mapping','局部调查示意','Local survey illustration','区域底图 · 纵向放大3倍','Regional map · vertical scale ×3'),
 'R19':('assets/concepts/bathymetry_surface_v2.png','海底立体巡游','Seafloor model fly-through','','','ETOPO 2022 · 纵向放大3倍','ETOPO 2022 · vertical scale ×3'),
 'R20':('storyboard/keyframes/V14_v1.png','海床近景','Seafloor close-up','','','科学重建','Reconstruction'),
 'R21':('storyboard/keyframes/V15_v1.png','端足类','Amphipod','放大 · 几厘米长','Magnified · a few centimeters','体色示意','Illustrative color'),
 'R22':('storyboard/keyframes/V16_diagram_v5.png','食物从哪里来','Where food comes from','','','示意','Illustration'),
 'R23':('storyboard/keyframes/V15b_diagram_v5.png','气泡、水与细胞','Gas pockets, water and cells','','','示意','Illustration'),
 'R24':('storyboard/keyframes/V17_diagram_v5.png','海沟的形成','How a trench forms','','','结构示意','Structural illustration'),
 'R25':('storyboard/keyframes/V18_v1.png','释放配重','Releasing ballast','上浮','Ascent','设计示意','Design illustration'),
 'R26':('storyboard/keyframes/V20_v1.png','回到海面','Back at the surface','','','科学重建','Reconstruction')
}

def put(path, data):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write-script',action='store_true');ap.add_argument('--actual',action='store_true');args=ap.parse_args()
 ctx=json.loads((WORK/'contexts.json').read_text(encoding='utf-8'))['lines']
 plan=json.loads((TOPIC/'_internal/production283/visual_plan.json').read_text(encoding='utf-8'))['shots']
 if args.write_script:
  raw={r['id']:r for who in ['lin','kai'] for r in json.loads((WORK/f'improv_{who}.json').read_text(encoding='utf-8'))['rows']}
  for revision in sorted(WORK.glob('improv_*_revision*.json')):
   raw.update({r['id']:r for r in json.loads(revision.read_text(encoding='utf-8'))['rows']})
  cuts=WORK/'selection_cuts.json'
  if cuts.exists():
   for cut in json.loads(cuts.read_text(encoding='utf-8'))['cuts']:
    field='text_'+cut['lang']
    if cut['before'] not in raw[cut['id']][field]:raise ValueError(cut['id'])
    raw[cut['id']][field]=raw[cut['id']][field].replace(cut['before'],cut['after'])
  assert set(raw)=={r['id'] for r in ctx}
  for lang in ['zh','en']:
   buf=['# 下潜一万一千米 · 视觉版v2' if lang=='zh' else '# A Journey to the Deepest Ocean · Visual v2',''];scene=None
   for row in ctx:
    if row['scene']!=scene:
     scene=row['scene'];buf.extend(['',f'## {scene} {TITLES[int(scene[1:])-1][lang=="en"]}',''])
    who=row['speaker'] if lang=='zh' else {'林':'Lin','凯':'Kai'}[row['speaker']]
    buf.append(f'- {row["id"]}: [{who}] {raw[row["id"]]["text_"+lang]}')
   (TOPIC/('script.en.md' if lang=='en' else 'script.md')).write_text('\n'.join(buf)+'\n',encoding='utf-8')
 sources={n:sha(TOPIC/n) for n in ['script.md','script.en.md']}
 lines={lang:{i:{'speaker':s,'text':t} for i,s,t in re.findall(r'^- (l\d+): \[([^\]]+)\] (.+)$',(TOPIC/('script.en.md' if lang=='en' else 'script.md')).read_text(encoding='utf-8'),re.M)} for lang in ['zh','en']}
 for lang in ['zh','en']:
  actual_path=TOPIC/'audio/preview/visual-v2'/('en' if lang=='en' else '')/'timeline.json'
  actual={s['id']:s for s in json.loads(actual_path.read_text(encoding='utf-8'))['shots']} if args.actual and actual_path.exists() else {}
  scenes=[];segments={};offset=0;sbscenes=[];schedule=[]
  for j,(zh,en) in enumerate(TITLES,1):
   sid=f's{j}';local=0;cues={};shots=[];sbshots=[];markup=['<style>#stage{background:#081521;overflow:hidden}.shot{position:absolute;inset:0;opacity:0}.frame{width:100%;height:100%;object-fit:cover}.frame.en{display:none}html[lang="en"] .frame.zh{display:none}html[lang="en"] .frame.en{display:block}.headline{position:absolute;left:84px;top:56px;font-size:52px;line-height:1.2;color:#fff;text-shadow:0 2px 10px #000}.scale{position:absolute;right:84px;top:68px;font-size:30px;max-width:650px;text-align:right;color:white;text-shadow:0 2px 10px #000}.truth{position:absolute;left:84px;top:142px;font-size:28px;color:white;text-shadow:0 2px 10px #000}.diagram .headline,.diagram .scale,.diagram .truth{color:#233b4a;text-shadow:none}</style>'];js=[]
   scene_plan=[s for s in plan if s['scene']==sid]
   def start_expr(index):
    target=scene_plan[index]
    target_ids=[r['id'] for r in ctx if r['shot']==target['id']]
    if target_ids:return f'Math.max(0,EDU.t("{target_ids[0]}")-.6)'
    if index+1<len(scene_plan):return f'({start_expr(index+1)}-{target["seconds"]})'
    return f'(EDU.S.duration-{target["seconds"]})'
   for shot_index,sh in enumerate(scene_plan):
    key=sh['id'];ids=[r['id'] for r in ctx if r['shot']==key];speech=[{'id':i,**lines[lang][i]} for i in ids]
    if actual:
     duration=actual[key]['duration'];pairs=[(v['start'],v['end']) for v in actual[key]['lines']]
    else:
     t=.6;pairs=[]
     for row in speech:
      units=len(re.findall(r'[\u4e00-\u9fff]',row['text'])) if lang=='zh' else len(row['text'].split());dur=max(1.2,units/(4.2 if lang=='zh' else 2.5));pairs.append((t,t+dur));t+=dur+.35
     duration=max(sh['seconds'],math.ceil(t+.8))
    for i,(a,b) in zip(ids,pairs):cues[i]=[round(local+a,3),round(local+b,3)]
    src,tz,te,sz,se,nz,ne=VISUALS[key]
    image=TOPIC/src
    if lang=='en' and '_diagram_v5.png' in src:image=TOPIC/src.replace('_diagram_v5.png','_diagram_v5.en.png')
    if not image.exists():raise FileNotFoundError(image)
    cache=TOPIC/f'assets/preview_v2/{key}{".en" if lang=="en" else ""}.png';cache.parent.mkdir(parents=True,exist_ok=True)
    if not cache.exists() or sha(cache)!=sha(image):shutil.copy2(image,cache)
    cls=' diagram' if '_diagram' in src else ''
    imgs=''.join(f'<img class="frame {lg}" src="img/preview_v2/{key}{".en" if lg=="en" else ""}.png">' for lg in ['zh','en'])
    markup.append(f'<section class="shot{cls}" id="{key}">{imgs}<h1 class="headline" data-zh="{html.escape(tz)}" data-en="{html.escape(te)}"></h1><div class="scale" data-zh="{html.escape(sz)}" data-en="{html.escape(se)}"></div><div class="truth" data-zh="{html.escape(nz)}" data-en="{html.escape(ne)}"></div></section>')
    begin=start_expr(shot_index)
    end=start_expr(shot_index+1) if shot_index+1<len(scene_plan) else 'EDU.S.duration'
    js.extend([f'EDU.in("#{key}",{begin},{{d:.15,y:0}});',f'EDU.out("#{key}",({end})-.15,{{d:.12,y:0}});'])
    rel=image.relative_to(ROOT).as_posix()
    shots.append({'id':key,'title':sh['focus'],'image':rel,'lines':speech,'min':sh['seconds'],'note':(nz if lang=='zh' else ne)+'；静帧试听参考，动态待生成'})
    sbshots.append({'id':key,'key':key,'panel':key,'title':sh['focus'],'duration':duration,'image':{'path':rel},'lines':ids,'dialogue':[{'id':i,'speaker':lines['zh'][i]['speaker'],'text':lines['zh'][i]['text'],'text_en':lines['en'][i]['text']} for i in ids],'note':sh['action']+'。当前仅静帧参考，非动态成片。','graphic':tz+'；'+sz+'；'+nz,'visual_source':'v2概念图或已有静帧/代码示意复用；逐镜动态待生成','cast':[]})
    schedule.append({'id':key,'scene':sid,'start':round(offset+local,3),'duration':duration,'lines':ids,'image':rel,'title':tz if lang=='zh' else te})
    local+=duration
   (TOPIC/f'scenes/web/{sid}.html').write_text('\n'.join(markup)+'\n<script>\n'+'\n'.join(js)+'\n</script>',encoding='utf-8')
   segments[sid]={'title':zh if lang=='zh' else en,'offset':offset,'duration':local,'lines':cues};offset+=local
   scenes.append({'id':sid,'title':zh if lang=='zh' else en,'shots':shots})
   sbscenes.append({'id':sid,'location':zh,'time':'航程与调查时间压缩','purpose':zh,'shots':sbshots})
  put(TOPIC/('timeline.en.json' if lang=='en' else 'timeline.json'),{'estimated':not bool(actual),'source':'audio_preview actual' if actual else 'v2 planning estimate','total':offset,'segments':segments})
  put(WORK/f'screen_schedule_{lang}.json',{'timing':'actual audio' if actual else 'planned display timing, not audio measurement','shots':schedule})
  aliases={'林':'林','凯':'凯'} if lang=='zh' else {'林':'Lin','凯':'Kai'}
  voices={aliases[who]:json.loads((ROOT/f'ai_videos/edu_videos/tansuo/_shared/cast/{folder}/voice.json').read_text(encoding='utf-8'))['voices'][lang] for who,folder in [('林','lin'),('凯','kai')]}
  put(TOPIC/('audio/preview_manifest.en.json' if lang=='en' else 'audio/preview_manifest.json'),{'title':'深海探索 · 视觉v2 · 整集音频试听' if lang=='zh' else 'Deep Ocean · Visual v2 · Full audio review','path':REL,'lang':lang,'audio_version':'visual-v2','source_sha256':sources,'voices':voices,'defaults':{'lead':.6,'gap':.35,'tail':.8,'min':5,'max':30},'scenes':scenes,'languages':[{'lang':'zh','label':'中文','preview':REL+'/audio_preview.json'},{'lang':'en','label':'English','preview':REL+'/audio_preview.en.json'}],'notes':[{'title':'试听状态','items':['画面为静帧参考；尚未生成动态视频。','地形据ETOPO2022栅格制作，显示纵向放大3倍，非本次即时测量；他处动物记录单独标识。','远程ASR与实际回听未做，须用户听审当前声音后再出视频。']}],'links':[{'label':'制作方案','path':REL+'/beats.md'},{'label':'研究精华','path':REL+'/research.md'}]})
  if lang=='zh':put(TOPIC/'storyboard/storyboard.json',{'title':'深海探索 · 下潜一万一千米 · 视觉v2','eyebrow':'新版视觉方案 · 静帧参考','version':'visual-v2-audio-preparation','lang':'zh','source_sha256':sources,'notes':['26镜新版视觉规划；静帧是复用参考或美术概念，动态尚未生成。','计划镜长服从实际音频与观察动作；区域地形据ETOPO2022栅格制作，显示纵向放大3倍。'],'scenes':sbscenes,'links':[{'label':'制作方案','path':REL+'/beats.md'}]})
 put(WORK/'build_receipt.json',{'sources':sources,'shots':len(plan),'lines':len(ctx),'actual_audio_used':args.actual,'video_generated':False})
 print('Built v2:',len(plan),'shots',len(ctx),'lines')

if __name__=='__main__':main()
