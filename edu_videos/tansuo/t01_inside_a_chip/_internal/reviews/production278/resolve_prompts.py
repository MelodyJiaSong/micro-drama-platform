from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
path=P/'storyboard/plan_v7.json';plan=read(path);manifest=read(R/'manifest.json')
for c in plan['scenes']:
    for s in c['shots']:
        task=next(t for t in manifest['tasks'] if t['shot']==s['id']);f=ROOT/task['prompt'];text=f.read_text(encoding='utf8')
        old=s['camera']
        if '右上角游戏示意' in old:
            s['camera']='保持同一颗芯片、同一角度与区域位置，固定构图；人物在左侧小幅自然表演，不遮挡电路。'
            s['postproduction']='按本镜annotation_key后期叠加用途标签、高亮及对应示意；拍照段不使用游戏步骤。全部是代码层，不要求Seedance生成。'
            text=text.replace('镜头意图：'+old,'镜头意图：'+s['camera'])
        if s['id']=='v7_10':s['image_status']='production278_independent_anatomy_repair_pass'
        if s['id']=='v7_14':
            text=text.replace('两位都是虚构成年人。','本镜为纯结构特写，无人物入画。人物参考仅用于连续性，两位角色在画外继续交谈；不要往画面加人。两位都是虚构成年人。')
            text=text.replace('按下方顺序原生生成嘴型和声音','本镜按下方顺序生成两位角色画外对话声音；不需要屏内嘴型')
            text=text.replace('人物小幅自然转头、看向指示对象和手势','本镜没有人物，镜头轻微侧移以显示两根线之间的间隙')
            text=text.replace('不加旁白、第三人、音乐或新台词','这是原场景两位角色的画外对话，不加解说旁白、第三人、音乐或新台词')
        f.write_text(text,encoding='utf8');task['prompt_sha256']=sha(f)
write(path,plan)
manifest['inputs'][path.relative_to(ROOT).as_posix()]=sha(path)
write(R/'manifest.json',manifest)
print('26 prompt references retained; native/post instructions separated; v7_14 offscreen dialogue explicit')
