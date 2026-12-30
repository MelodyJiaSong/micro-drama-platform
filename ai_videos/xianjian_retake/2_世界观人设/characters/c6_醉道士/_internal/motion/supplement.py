"""独立的静帧补件。仅通过本项目的请求审计入口。"""
from film import HOME,PROMPTS,C,ROOT,LOOK,folder,PHOTO,SUBJECT,SCENE
import hashlib,sys,subprocess,datetime
from PIL import Image
def submit(i,version,subject,description,refs):
    out=folder(i)/'ref'/'film'/version/(subject+'.png')
    p=PROMPTS/f'k{6000+i}'/version/(subject+'.txt')
    log=p.with_suffix('.log')
    p.parent.mkdir(parents=True,exist_ok=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    if p.exists() and p.read_text(encoding='utf-8')!=description:raise ValueError('保留已有提示词')
    if not p.exists():p.write_text(description,encoding='utf-8')
    if out.exists() or log.exists():return
    cmd=[sys.executable,'tools/codex_image.py','--prompt-file',p.relative_to(ROOT).as_posix(),'--out',out.relative_to(ROOT).as_posix()]
    for f in refs:
        assert f.is_file()
        cmd.extend(['--ref',f.relative_to(ROOT).as_posix()])
    print(datetime.datetime.now().isoformat(),str(out),flush=True)
    with log.open('xb') as stream:
        proc=subprocess.run(cmd,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
    if proc.returncode or not out.exists():raise RuntimeError('核对审计和服务端任务状态 '+str(log))
    with Image.open(out) as im:
        print(im.size,hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)
        im.verify()
def close():
    base=folder(1)/'ref/film/v04/formation.png'
    submit(1,'v04','between',"""电影镜头换位。根据所给真人电影全景，拍同一时刻高机位近景，模拟镜头从剑环上方的一条缝里往下俯看。相机高度约为头部上方一米，画面上下左右均只拍到局部，不要拍全景。前景左右边缘各裁入一把失焦的冷白直剑，剑尖朝天，深色短柄朝下，冷蓝薄光与微小的水汽掠过镜头。两刃之间清楚看到画中这个男人仰起的眼睛，指向天的右手从画面左下角上举到脸的左侧不遮脸，两指并拢。左掌心向上平放于胸腹间。远处可见一截紫蓝光带、一道石缝与孤立的棕色小葫芦。绝无别的脸。视点必须真的从上方穿过环列的剑间拍他，背景只有虚焦的石地，不能见天空。图一给出相对位置和衣着，图二给出人脸。"""+PHOTO,[base,LOOK/'identity.png'])
    submit(1,'v04','stone',"""拍摄同一场的下一个动作细节，特写剑落石上的瞬间。横向宽银幕构图。现在不是空中列剑，群剑按顺序由画右向画左垂直向下插入山顶的黑灰色石坪。将机位放到贴近碎石处，近景对焦只在二十个落点中的三处，全部剑尖朝下，深褐色短剑柄在顶部，钢刃冷白，短黄铜剑格。只拍前景的三把剑，左剑离地只余两寸，中央的剑尖刚刚凿开岩缝激起一小蓬碎石，右剑已经插入地面，尘雾刚起。剑身上部可以裁出框外。不能出现火焰、夸张爆炸。背景完全失焦的男人的暗色袍角、分开的布鞋和倒地的小葫芦只作比例尺。图一用作材质和光色参考。图二只给动作空间和脚的位置，成图不能带任何三维模型质感或三维人物。"""+PHOTO,[base,HOME/'takes/v005/k6001/f0533.jpg'])
if __name__=='__main__':close()
