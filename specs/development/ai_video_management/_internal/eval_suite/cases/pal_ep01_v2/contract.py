"""EP01 · 对工作区实际资料包和审阅帧做确定性测量。无网络、模型和主观打分。"""
from pathlib import Path
import hashlib
import json
import re
import sys
from collections import Counter
from functools import lru_cache
from PIL import Image
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(x for x in HERE.parents if (x/'AGENTS.md').is_file())
sys.path.insert(0, str(ROOT))

EP = ROOT/'ai_videos/xianjian_retake/episodes/ep01'
OUT = EP/'_internal/eval_results/pal_ep01_v2'
ASSETS = EP.parents[1]/'2_世界观人设'
BASE = EP/'previews/ep01_seedance_720_v1'
NEXT = EP/'previews/ep01_blocking_v2'
ID = 'pal_ep01_v2'
RULES = {
 'asset':'资料包 · 参考仅来自人物、背景、道具资产目录，禁止 planning、board、预览和首帧引用',
 'leak':'资料包 · 即使改名或改角色，已知真人分镜与调度图原文件不得进入上传目录',
 'pack':'资料包 · 实际文件与清单逐项对齐，上传副本无多余文件，源文件与引用指纹相符',
 'prompt':'提示词 · 不绑定首帧或切镜图，不要求停住构图，不逐秒规定表情和机位',
 'speech':'提示词 · 引用说话者声样，禁配乐，保留对白或明确无对白',
 'set':'摄影 · 每段含实景空镜和同地点固定的光色说明，门槛戏采用同一背景',
 'master':'剪辑 · 93 镜按播放顺序被主表演段恰好覆盖一次，每段不超 30 秒',
 'angles':'剪辑 · 讨酒、交接及上剑各有完整主表演和单独补拍指令',
 'seat':'场记 · 讨酒及喝酒提示词明确倚坐，不含站起指令',
 'pot':'道具 · 白瓷壶是独立资产，同一文件覆盖端酒、喝酒、还壶及索赔',
 'pass':'场记 · 递壶、接壶、饮酒、还壶、验空按序在同一主表演里完成',
 'state':'场记 · 逐图核对酒壶持有者、右手、余量、褐葫芦及道士坐姿，禁止跳步',
 'dream':'节奏 · 3 秒内现龙影，助跑到站稳不少于 4 秒，飞行在撞壁前，梦醒衔接原声',
 'single':'图片 · S5 ST6–9 每幅调度图必须恰有一处白釉高光连通区，单区域不少于 500 像素',
 'source':'图片 · 指定林地、山洞和后厨必须用核过的净景取景，禁止原景人物或托盘重复入画',
 'format':'图片 · 审阅图逐张能解码、16:9、至少 1280×720、文件不重复',
 'palette':'图片 · 清单指定的主角色块须在表演区域实际出现，门槛双人镜需同时见蓝灰两色',
 'color':'图片 · 同场景相同取景留出的背景校色区，RGB 通道均值最大偏差不超过 6 级',
 'time':'预览 · 六场 93 镜首尾相接，画格严格递增，113 句字幕及整集音轨与原版绑定',
}
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))
def save(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
@lru_cache(None)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def short(s):
    return s.removeprefix('ep1_').replace('s','',1).replace('_st','.')
def path_for(key):
    _,sc,n=key.split('_')
    return EP/'scenes'/sc/('groups' if n.startswith('g') else 'shots')/n/'资料包'
def frame_key(i):
    return i['chapter'][1:]+'.'+re.search(r'\bst(\d+)',i['title'])[1]
def cues():
    def ts(t):
        h,m,s=t.replace(',','.').split(':')
        return round(float(s)+int(m)*60+int(h)*3600,3)
    for match in re.finditer(r'(?m)^(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)\n([^\n]+)',(BASE/'_internal/zh.srt').read_text(encoding='utf-8-sig')):
        yield dict(t=ts(match[1]),end=ts(match[2]),text=match[3])
def expected():
    return list(dict.fromkeys(frame_key(i) for i in read(BASE/'preview.json')['items']))
def media_test(im,colors):
    # 24-bit PNG plates reserve a small clean reference patch, outside reflected highlights.
    w,h=im.size
    rgb=im.convert('RGB')
    sample=rgb.crop((w//24,h//28,w-w//24,h*9//10))
    rgb8 = np.asarray(sample)
    counts = None if not colors else (rgb8[:,:,0].astype('int32')*65536+rgb8[:,:,1].astype('int32')*256+rgb8[:,:,2])
    missing = [key for key,(r,g,b) in colors.items() if np.count_nonzero(counts==r*65536+g*256+b)<200]
    return (w>=1280 and 9*w==16*h,missing,tuple(round(v) for v in rgb.crop((8,8,64,48)).resize((1,1),Image.Resampling.BOX).getpixel((0,0))))
def glaze(im):
    # Only applies to the fixed flat-ink plate style at 1280×720. Not object detection on generated film.
    pixels = np.asarray(im.convert('RGB'))
    mask = cv2.inRange(pixels,(248,240,227),(255,255,247))
    return sum(int(row[-1]>=500) for row in cv2.connectedComponentsWithStats(mask,connectivity=8)[2][1:])
def reference_ok(r):
    f=(ROOT/r['src']).resolve()
    return (any(f.is_relative_to((ASSETS/x).resolve()) for x in ['props','background','characters'])
            and not re.search(r'first.frame|_cut\d|overhead|storyboard|/board/|/planning/|首帧|分镜|俯视站位|切镜图|走位预演',str(r),re.I))
def loose(t):
    return not re.search(r'first.frame|_cut\d|首帧|切镜参考|保持最后|维持呼吸|\d+(?:\.\d+)?\s*(?:至|[-–~—])\s*\d+(?:\.\d+)?\s*秒',t,re.I)
def seated(t):
    return '倚坐' in t and not re.search('站直|站起|起身|起立',t)
def sequence(t,parts):
    pos=0
    for x in parts:
        idx=t.find(x,pos)
        if idx<0: return False
        pos=idx+len(x)
    return True
HAND=['逍遥递壶','道士接壶','仰头喝','还壶','倒转空壶']
STATES=['李·有酒','共·有酒','道·有酒','道·空','共·空','李·空']
def chain(frames):
    vals=[]
    for f in frames:
        if f.get('grip')!='右' or f.get('seated')!=True or f.get('gourd')!='腰' or not f.get('pot'): return False
        if not vals or vals[-1]!=f['pot']: vals.append(f['pot'])
    return vals==STATES
def dream(frames):
    ticks={f.get('beat'):f['t'] for f in frames}
    parts=['影','唤剑','破石','助跑','跃起','踏剑','失衡','站稳','穿云','入洞','撞壁','坠落','紫袖','梦醒']
    return (all(x in ticks for x in parts) and all(ticks[x]<ticks[y] for x,y in zip(parts,parts[1:]))
            and ticks['影']<=3 and ticks['站稳']-ticks['助跑']>=4 and 34<=ticks['梦醒']<=35)
def inspect():
    old=False
    sha.cache_clear()
    review=read(BASE/'preview.json' if old else NEXT/'audio_preview.json')
    films=read(EP/'prompts.json')['content']['scenes']
    problems={k:[] for k in RULES}
    plates=read(HERE/'plates.json')
    for f,digest in plates.items():
        if sha(ROOT/f)!=digest: problems['source'].append(f)
    def test(k,ok,why):
        if not ok: problems[k].append(str(why))
    panels=[(frame_key(i),f) for i in review['items'] for f in i.get('frames',[i])]
    keys=expected()
    test('time',[frame_key(i) for i in review['items']]==keys and len(keys)==93,'镜号')
    end=0
    for i in review['items']:
        times=[f['t'] for f in i.get('frames',[i])]
        test('time',abs(i['t']-end)<.001 and times and times[0]==i['t'] and all(a<b for a,b in zip(times,times[1:]+[i['end']])),i['title'])
        end=i['end']
    test('time',abs(end-10061/30)<.001 and review.get('cues')==list(cues()) and len(list(cues()))==113 and
         bool(review.get('audio')) and sha(ROOT/review['audio'])==sha(BASE/'_internal/mix.wav'),'字幕或音轨未绑定')
    banned={sha(f) for n in range(1,7) for f in (EP/'scenes'/f's{n}'/'shots').glob('*/planning/*.png')}
    seen=set()
    colors={}
    doubles=0
    for k,f in panels:
        path=ROOT/f['image']
        h=sha(path)
        banned.add(h)
        with Image.open(path) as im:
            if k in ['5.6','5.7','5.8','5.9']:
                test('single',not old and im.size==(1280,720) and glaze(im)==1,path.name)
            fmt,missing,patch=media_test(im,f.get('inks',{}))
        test('format',fmt and h not in seen,path.name)
        seen.add(h)
        test('palette',not missing and ('inks' in f) and (bool(f.get('insert')) or bool(f['inks'])),path.name+str(missing))
        if k.startswith('3.') and {'1','6'}<=set(f.get('inks',{})) and not missing: doubles+=1
        plate=f.get('plate')
        test('color',bool(plate) and max(abs(x-y) for x,y in zip(colors.setdefault(plate,patch),patch))<=6,path.name)
    test('color',any(n>=3 for n in Counter(f.get('plate') for _,f in panels).values()),'缺少可比较机位')
    test('palette',doubles>=2,'门槛双人镜')
    test('dream',dream([f for k,f in panels if k.startswith('1.')]),'S1 开场')
    tasting=[f for k,f in panels if k in ['5.6','5.7','5.8','5.9']]
    test('state',chain(tasting) and all(f.get('seated') for k,f in panels if k.startswith('3.')),'门槛及交接')
    mains=[]
    packs={}
    pot=set()
    for scene in films:
        for shot in scene['shots']+scene.get('groups',[]):
            key=shot['id']
            folder=path_for(key)
            man=read(folder/'manifest.json')
            text=(folder/'prompt.txt').read_text(encoding='utf8')
            refs=man['refs']
            packs[key]=text
            paths={r['src'] for r in refs}
            names={'manifest.json','prompt.txt'}|{r[a] for r in refs for a in ['file','upload']}
            actual={f.relative_to(folder).as_posix() for f in folder.rglob('*') if f.is_file()}
            test('pack',names==actual and all(sha(folder/r['file'])==r['sha256']==sha(ROOT/r['src']) for r in refs)
                 and {r['path'] for r in shot['refs']}==paths and man['prompt_sha256']==hashlib.sha256(shot['text'].encode()).hexdigest(),key)
            from tools.shot_pack import filled
            test('pack',text.rstrip()==filled(shot['text'],shot['refs']).rstrip(),key)
            test('leak',not any(sha(folder/y) in banned for y in actual-{'prompt.txt','manifest.json'}),key)
            test('asset',bool(refs) and all(reference_ok(r) for r in refs),key)
            for n in (88,90,33):
                if any('/bg'+str(n)+'_' in x and x not in plates for x in paths): test('source',False,key)
            if key in ['ep1_s1_st1','ep1_s1_st25','ep1_s4_st8']:
                test('source',not paths.isdisjoint(plates),key)
            test('prompt',loose(text),key)
            test('speech',bool(re.search('不加配乐|禁止配乐|不要背景音乐或配乐',text)) and ('无对白' in text or any(r['kind']=='audio' for r in refs)),key)
            ids=[short(x) for x in shot.get('shots',[key])]
            test('set',any('/background/' in x for x in paths) and '光色基准' in text and (not set(ids).intersection(['3.3','3.4','5.6','5.7','5.8','5.9']) or any('/bg30_' in x for x in paths)),key)
            if 'shots' in shot:
                mains+=ids
                test('master',0<shot['duration']<=30,key)
            if set(ids).intersection(['3.3','3.4','3.6','3.8','5.5','5.6','5.7','5.8','5.9']):
                test('seat',seated(text),key)
            if set(ids).intersection(['4.8','4.9','4.12','4.18','5.3','5.6','5.7','5.8','5.9','6.1','6.2']):
                ps=[r['sha256'] for r in refs if '/props/p27_' in r['src']]
                pot.update(ps)
                test('pot',len(ps)==1,key)
    test('master',mains==keys,'主表演顺序 / 覆盖')
    test('pot',len(pot)==1,'壶的版本数量')
    test('pass',any('_g' in key and sequence(t,HAND) for key,t in packs.items()),'S5 ST6–9')
    for key in ['s1_st24','s3_st4','s5_st7']:
        test('angles',any('补拍' in t and key in k for k,t in packs.items()) and any('主表演' in t and k.startswith('ep1_'+key[:2]+'_g') for k,t in packs.items()),key)
    return {k:sorted(set(v)) for k,v in problems.items()}

def controls():
    # Fixed negative and positive pairs. All are mutations of the same minimal fixture.
    good=[{'t':t,'beat':b} for t,b in enumerate('影 唤剑 破石 助跑 跃起 踏剑 失衡 站稳 穿云 入洞 撞壁 坠落 紫袖 梦醒'.split())]
    good[-1]['t']=34.47
    hands=[dict(grip='右',pot=v,seated=True,gourd='腰') for v in STATES]
    tests=[(dream,good,good[:5]+good[6:]),(chain,hands,hands[:-2]+hands[-1:]),
           (chain,hands,[*hands[:-1],dict(hands[-1],grip='左')]),(seated,'一直倚坐','倚坐又站起'),
           ((lambda t:sequence(t,HAND)),''.join(HAND),''.join(reversed(HAND))),
           (reference_ok,dict(src=(ASSETS/'props/x.png').as_posix()),dict(src=(EP/'scenes/s4/shots/st8/planning/photo.png').as_posix())),
           (loose,'镜头随他转身','1.25–2.33 秒 转头'),(loose,'以人设校正','以首帧确定表情')]
    for func,yes,no in tests:
        if not func(yes) or func(no): raise RuntimeError(str(func))
    for color,ok in [((40,80,160),True),((40,80,159),False)]:
        fmt,missing,_=media_test(Image.new('RGB',(1280,720),color),{'1':[40,80,160]})
        if not fmt or (not missing)!=ok: raise RuntimeError('RGB probe')
    img=Image.new('RGB',(1280,720),'black')
    for i in range(3):
        if i: img.paste((252,251,240),(i*100,150,i*100+20,181))
        if glaze(img)!=i: raise RuntimeError('glaze')
    return len(tests)+2


if __name__=='__main__':
    controls_count=controls()
    results=inspect()
    save(OUT/'production_check.json',dict(rules=RULES,controls=controls_count,runner_sha256=sha(Path(__file__)),violations=results,inputs={str(f.relative_to(ROOT)):sha(f) for f in (NEXT/'audio_preview.json',EP/'prompts.json',EP/'filming.json')}))
    print({k:len(v) for k,v in results.items()})
    if any(results.values()):raise SystemExit(1)

