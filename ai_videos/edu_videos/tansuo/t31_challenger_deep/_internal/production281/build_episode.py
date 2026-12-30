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
WORK = TOPIC / '_internal/production281'
REL = TOPIC.relative_to(ROOT).as_posix()
TITLES = {
 's1': ('去海洋最深处', 'Heading for the deepest ocean'),
 's2': ('阳光消失以后', 'Below the sunlight'),
 's3': ('水压与耐压舱', 'Pressure and the pressure hull'),
 's4': ('黑暗里的食物与鱼', 'Food and fish in the darkness'),
 's5': ('抵达挑战者深渊', 'At Challenger Deep'),
 's6': ('海沟与返航', 'The trench and the return'),
}
LABELS = {
 'V01': ('西太平洋 · 马里亚纳海沟', 'Western Pacific · Mariana Trench', '海面', 'Sea surface'),
 'V02': ('目的地：挑战者深渊', 'Destination: Challenger Deep', '目标约10.9 km', 'Target ~10.9 km'),
 'V03': ('阳光逐渐变弱', 'Fading sunlight', '微光带', 'Twilight zone'),
 'V04': ('灯笼鱼', 'Lanternfish', '发光器', 'Light organs'),
 'V05': ('太阳光照不到这里', 'Below the reach of sunlight', '约1000 m以下', 'Below ~1,000 m'),
 'V06': ('舱内与舱外的压力', 'Inside vs outside pressure', '耐压舱', 'Pressure hull'),
 'V07': ('压力演示', 'Pressure demonstration', '各方向作用', 'Pressure from all directions'),
 'V08': ('球形耐压舱', 'Spherical pressure hull', '舱内接近海面气压', 'Cabin near surface pressure'),
 'V09': ('海雪 · 下沉颗粒', 'Marine snow · sinking particles', '有机物的一条去向', 'One route for organic matter'),
 'V10': ('狮子鱼', 'Snailfish', '他处记录 · 约8000 m', 'Other survey sites · ~8,000 m'),
 'V11': ('继续下潜', 'Going deeper', '最深处尚无确认鱼类记录', 'No confirmed fish sightings at Challenger Deep'),
 'V12': ('探照灯照到了海床', 'The lights reach the seafloor', '约10.9 km', '~10.9 km'),
 'V13': ('挑战者深渊', 'Challenger Deep', '海面下约10.9 km', '~10.9 km below the surface'),
 'V14': ('有东西在动', 'Something is moving', '海床近景', 'Seafloor close-up'),
 'V15': ('端足类', 'Amphipod', '放大观察 · 几厘米长', 'Magnified · a few centimeters long'),
 'V15b': ('气泡与活体不同', 'Gas pockets and living tissue differ', '一般物理与生理示意', 'Physical and physiological diagram'),
 'V16': ('食物与上层海洋相连', 'Food connects the depths to the upper ocean', '物质输运示意', 'Material-transport diagram'),
 'V17': ('海沟的形成', 'How a trench forms', '地质过程示意', 'Geological process diagram'),
 'V18': ('释放配重，上浮', 'Releasing ballast to rise', '上浮示意', 'Ascent schematic'),
 'V19': ('阳光回来了', 'Sunlight again', '', ''),
 'V20': ('回到海面', 'Back at the surface', '本期探索结束', 'End of the journey'),
}


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def image_for(shot, lang):
    if shot['kind']=='diagram':
        revised=TOPIC/f'storyboard/keyframes/{shot["id"]}_diagram_v3{ ".en" if lang=="en" else ""}.png'
        if revised.is_file():return revised
    if shot['id'] in ['V03','V11']:
        revised=TOPIC/f'storyboard/keyframes/{shot["id"]}_v2.png'
        if revised.is_file(): return revised
    if shot['kind'] == 'existing':
        return TOPIC / shot['image']
    suffix = '_diagram' + ('.en' if lang == 'en' else '') if shot['kind'] == 'diagram' else '_v1'
    return TOPIC / f'storyboard/keyframes/{shot["id"]}{suffix}.png'


def parse_script(lang):
    name = 'script.en.md' if lang == 'en' else 'script.md'
    return {lid: {'speaker':speaker, 'text':text} for lid,speaker,text in
            re.findall(r'^- (l\d+): \[([^\]]+)\] (.+)$', (TOPIC/name).read_text(encoding='utf-8'), re.M)}


def write_scripts(contexts):
    raw = {}
    for name in ['lin','kai']:
        for row in json.loads((WORK/f'improv_{name}.json').read_text(encoding='utf-8'))['rows']:
            raw[row['id']] = row
    revisions = ['improv_lin_revision1.json','improv_kai_revision1.json','improv_kai_revision2.json','improv_kai_revision3.json','improv_lin_revision2.json']
    for name in revisions:
        path=WORK/name
        if path.is_file():
            for row in json.loads(path.read_text(encoding='utf-8'))['rows']:
                raw[row['id']]=row
    cuts_path=WORK/'editorial_cuts.json'
    if cuts_path.is_file():
        for cut in json.loads(cuts_path.read_text(encoding='utf-8'))['cuts']:
            if (WORK/'improv_lin_revision2.json').is_file() and cut['id'] in {r['id'] for r in json.loads((WORK/'improv_lin_revision2.json').read_text(encoding='utf-8'))['rows']}:continue
            field='text_'+cut['lang'];value=raw[cut['id']][field]
            if cut['before'] not in value:raise ValueError(f'编辑剪短未匹配：{cut["id"]}')
            raw[cut['id']][field]=value.replace(cut['before'],cut['after'])
    for lang in ['zh','en']:
        text = ['# 下潜一万一千米' if lang == 'zh' else '# A Journey to the Deepest Ocean', '']
        current = None
        for row in contexts['lines']:
            sid = row['scene']
            if sid != current:
                text.extend(['', f'## {sid} {TITLES[sid][lang == "en"]}', ''])
                current = sid
            speaker = row['speaker'] if lang == 'zh' else {'林':'Lin','凯':'Kai'}[row['speaker']]
            text.append(f'- {row["id"]}: [{speaker}] {raw[row["id"]]["text_"+lang]}')
        (TOPIC/('script.md' if lang == 'zh' else 'script.en.md')).write_text('\n'.join(text)+'\n',encoding='utf-8')
    put(WORK/'dialogue_selection.json', {'method':'逐角色独立即兴及本人修订后，保留完整原句；l29移至解释镜V15b，新加林l38回应；未拼接句内逻辑',
        'improv_workers': {'林':'lin_improv','凯':'kai_improv'},
        'inputs': {name:sha(WORK/name) for name in ['improv_lin.json','improv_kai.json',*revisions] if (WORK/name).is_file()}})


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--from-improv',action='store_true');ap.add_argument('--actual-audio',action='store_true');args=ap.parse_args()
    contexts=json.loads((WORK/'dialogue_contexts.json').read_text(encoding='utf-8'))
    plan=json.loads((WORK/'visual_plan.json').read_text(encoding='utf-8'))['shots']
    if args.from_improv: write_scripts(contexts)
    lines={lang:parse_script(lang) for lang in ['zh','en']}
    fingerprints={name:sha(TOPIC/name) for name in ['script.md','script.en.md']}
    byshot={s['id']:[r['id'] for r in contexts['lines'] if r['shot']==s['id']] for s in plan}
    put(TOPIC/'package.json', {'title':{'zh':'下潜一万一千米','en':'A Journey to the Deepest Ocean'},'chapters':{},
        'ai_notice':{'zh':'AI生成画面 · 科学重建 · 虚构航程','en':'AI-generated imagery · scientific reconstruction · fictional journey'}})
    if not (TOPIC/'learning.json').exists():
        put(TOPIC/'learning.json', {'objectives':['区分海洋不同深度的光照与代表生物，避免把所有深海景物拼到最深处','解释耐压舱内外压差与含气材料压缩，知道演示不能直接推断活体变化','说明挑战者深渊仍有小型生命，并把食物供给连接到上层海洋与坡面输运'],
          'transfer_questions':[{'question':'把一条马里亚纳八千米附近拍到的狮子鱼放在一万零九百米海床画面中，是否有证据？','expected':'没有；记录地点和深度必须分别说明，不能把别的调查重建当本潜点目击。'},{'question':'泡沫杯缩小，是否证明海底动物也会同样被压扁？','expected':'不能；含气泡材料的压缩与已适应高压的活体不同。'},{'question':'没有太阳光，深处的食物怎样来？','expected':'部分上层有机物下沉并可沿坡面输运；途中也会被摄食或分解。'}],
          'misconceptions':['200米处瞬间全黑','八千米以下绝对没有鱼','身体柔软就必然耐压','海雪是冰雪或会自己发光','挑战者深渊底部必有黑烟囱和管虫森林'], 'human_test':'未执行；AI审查不替代真人理解测验'})
    for lang in ['zh','en']:
        preview_timeline = TOPIC/'audio/preview/research-v1'/('en' if lang=='en' else '')/'timeline.json'
        actual = json.loads(preview_timeline.read_text(encoding='utf-8')) if args.actual_audio and preview_timeline.exists() else None
        actual_shots={s['id']:s for s in actual['shots']} if actual else {}
        scenes=[]; segments={}; allshots=[]; offset=0
        for sid,(zh,en) in TITLES.items():
            selected=[s for s in plan if s['scene']==sid]
            scene={'id':sid,'title':en if lang=='en' else zh,'subtitle':'科学重建 · 虚构航程' if lang=='zh' else 'Scientific reconstruction · fictional journey','shots':[]}
            cues={}; local=0
            markup=['<style>#stage{background:#101820;overflow:hidden}.shot{position:absolute;inset:0;opacity:0}.frame{width:100%;height:100%;object-fit:cover}.frame.en{display:none}html[lang="en"] .frame.zh{display:none}html[lang="en"] .frame.en{display:block}.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,12,18,.7),transparent 35%,transparent 70%,rgba(4,12,18,.35))}.headline{position:absolute;left:84px;top:62px;color:#fff;font-size:54px;line-height:1.15;max-width:1080px;margin:0;text-shadow:0 2px 12px #000}.scale{position:absolute;right:84px;top:64px;max-width:610px;text-align:right;color:#fff;font-size:32px;line-height:1.3;text-shadow:0 2px 12px #000}.truth{position:absolute;left:84px;bottom:190px;max-width:1740px;color:#fff;font-size:30px;line-height:1.3;text-shadow:0 2px 8px #000}.diagram .frame{object-fit:contain}.diagram .shade,.diagram .headline,.diagram .scale,.diagram .truth{display:none}</style>']
            js=[]
            for shot_index, shot in enumerate(selected):
                key=shot['id']; ids=byshot[key]; speech=[{'id':i,**lines[lang][i]} for i in ids]
                if actual:
                    ac=actual_shots[key];duration=ac['duration'];relative=ac['lines']
                    for i,cue in zip(ids,relative):cues[i]=[round(local+cue['start'],3),round(local+cue['end'],3)]
                else:
                    t=.6
                    for ln in speech:
                        units=len(re.findall(r'[\u4e00-\u9fff]',ln['text'])) if lang=='zh' else len(ln['text'].split())
                        dur=max(1.2,units/(4.2 if lang=='zh' else 2.5))
                        cues[ln['id']]=[round(local+t,3),round(local+t+dur,3)];t+=dur+.35
                    duration=max(5,math.ceil(t+.65))
                src=image_for(shot,lang)
                if not src.is_file():raise FileNotFoundError(src)
                cache=TOPIC/'assets/preview_frames'/f'{key}{".en" if lang=="en" else ""}.png';cache.parent.mkdir(parents=True,exist_ok=True)
                if not cache.exists() or sha(cache)!=sha(src):shutil.copy2(src,cache)
                title_zh,title_en,scale_zh,scale_en=LABELS[key]
                truth_zh,truth_en=('科学重建 · 虚构航程','Scientific reconstruction · fictional journey')
                if key=='V04':truth_zh,truth_en='中层生态示意 · 非本潜点实拍','Midwater ecological reconstruction · not a recorded encounter'
                if key=='V10':truth_zh,truth_en='他处记录重建 · 非最深点','Other-site reconstruction · not the deepest point'
                if key in ['V14','V15']:truth_zh,truth_en='体色示意','Illustrative color'
                diag=' diagram' if shot['kind']=='diagram' else ''
                images=''.join(f'<img class="frame {lg}" src="img/preview_frames/{key}{".en" if lg=="en" else ""}.png">' for lg in ['zh','en'])
                markup.append(f'<section id="{key}" class="shot{diag}">{images}<div class="shade"></div><h1 class="headline" data-zh="{html.escape(title_zh)}" data-en="{html.escape(title_en)}"></h1><div class="scale" data-zh="{html.escape(scale_zh)}" data-en="{html.escape(scale_en)}"></div><div class="truth" data-zh="{html.escape(truth_zh)}" data-en="{html.escape(truth_en)}"></div></section>')
                first = ids[0]
                js.append(f'EDU.in("#{key}",Math.max(0,EDU.t("{first}")-.6),{{d:0.15,y:0}});')
                if shot_index + 1 < len(selected):
                    next_first = byshot[selected[shot_index+1]['id']][0]
                    end_expr = f'EDU.t("{next_first}")-.75'
                else:
                    end_expr = 'EDU.S.duration-.15'
                js.append(f'EDU.out("#{key}",{end_expr},{{d:0.12,y:0}});')
                image=src.relative_to(ROOT).as_posix()
                scene['shots'].append({'id':key,'title':shot['title'],'image':image,'lines':speech,'min':5,'note':truth_en if lang=='en' else truth_zh})
                allshots.append(shot|{'key':key,'panel':key,'image':{'path':image},'duration':duration,'lines':ids,'dialogue':[{'id':i,'speaker':lines['zh'][i]['speaker'],'text':lines['zh'][i]['text'],'text_en':lines['en'][i]['text']} for i in ids],
                  'scale':scale_zh,'graphic':title_zh+'；'+scale_zh+'；'+truth_zh,'note':'静帧与解释图候选；未生成动态视频，未用户听审。','visual_source':'代码解释图' if shot['kind']=='diagram' else 'Codex静帧候选，拟Seedance动态','sourceLinks':[],'cast':shot.get('cast',[])})
                local+=duration
            scene_source=TOPIC/f'scenes/web/{sid}.html';scene_source.parent.mkdir(parents=True,exist_ok=True)
            scene_source.write_text('\n'.join(markup)+'\n<script>\n'+'\n'.join(js)+'\n</script>',encoding='utf-8')
            segments[sid]={'title':en if lang=='en' else zh,'offset':offset,'duration':local,'lines':cues};offset+=local;scenes.append(scene)
        put(TOPIC/('timeline.en.json' if lang=='en' else 'timeline.json'),{'estimated':not bool(actual),'source':'audio_preview actual' if actual else 'script planning estimate','total':offset,'segments':segments})
        aliases={'林':'Lin','凯':'Kai'} if lang=='en' else {'林':'林','凯':'凯'}
        voices={aliases[who]:json.loads((ROOT/f'ai_videos/edu_videos/tansuo/_shared/cast/{name}/voice.json').read_text(encoding='utf-8'))['voices'][lang] for who,name in [('林','lin'),('凯','kai')]}
        put(TOPIC/('audio/preview_manifest.en.json' if lang=='en' else 'audio/preview_manifest.json'),{'title':'探索 · 深海 t31：下潜一万一千米' if lang=='zh' else 'Exploration · t31: A Journey to the Deepest Ocean','path':REL,'lang':lang,'voices':voices,'source_sha256':fingerprints,'audio_version':'research-v1','preview_audio_only':True,'defaults':{'lead':.6,'gap':.35,'tail':.8,'min':5,'max':30},'review_status':'pending_user_listening','scenes':scenes,'languages':[{'lang':'zh','label':'\u4e2d\u6587','preview':REL+'/audio_preview.json'},{'lang':'en','label':'English','preview':REL+'/audio_preview.en.json'}],'notes':[{'title':'预览边界' if lang=='zh' else 'Preview scope','items':['静帧与解释图配整集远程对白，用于出视频前听审；尚无Seedance动态。','科学重建与虚构航程，不冒称真实科考记录；端足类体色只作示意。','远程ASR与实际声音回听未做，用户听审待完成。']}],'links':[{'label':'研究精华','path':REL+'/research.md'},{'label':'中文讲稿','path':REL+'/script.md'},{'label':'English script','path':REL+'/script.en.md'}]})
        if lang=='zh':
            sbscenes=[{'id':sid,'location':TITLES[sid][0],'time':'科学重建 · 航程压缩','purpose':TITLES[sid][0],'shots':[s for s in allshots if s['scene']==sid]} for sid in TITLES]
            put(TOPIC/'storyboard/storyboard.json',{'title':'探索 · 深海 t31：下潜一万一千米','eyebrow':'教学视频 · 探索 · t31 深海','version':'research-v1','lang':'zh','source_sha256':fingerprints,'notes':['20镜静帧候选；无动态成片，用户音频听审待完成。','中层生物与他次鱼类资料为生态重建；约10.9km底部以小型生命为观察重点。'],'links':[{'label':'研究精华','path':REL+'/research.md'},{'label':'事实台账','path':REL+'/claims.json'}],'scenes':sbscenes})
    claimfile=TOPIC/'claims.json';claims=json.loads(claimfile.read_text(encoding='utf-8'))
    for c in claims['claims']:c['lines']=[r['id'] for r in contexts['lines'] if c['id'] in r.get('facts',[])]
    claims['status']='independent_research_passed_with_minor_qualifications';claims['research_review']='_internal/reviews/research_factcheck/receipt.json';put(claimfile,claims)
    put(WORK/'build_receipt.json',{'script_sha256':fingerprints,'shots':len(plan),'lines':len(contexts['lines']),'audio_timeline_used':args.actual_audio,'stage':'audio_review_preparation','video_generated':False})
    print('Built bilingual scripts/materials:',len(plan),'shots',len(contexts['lines']),'lines')


if __name__=='__main__':main()
