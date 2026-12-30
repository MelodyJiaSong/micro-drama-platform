"""Only the repository's audited still-image entry point. Originals are write-once."""
from baseline import *
import sys, os, subprocess, datetime as dt, re
base=Path.cwd()
identity=home.parents[1]/'_internal/recast_X48/B_selected'
def make_image(n,edition,label,pose,reference,description,refs=None,actor=True):
    assert re.fullmatch(r'[A-Za-z0-9_\-]+',edition+label)
    from release import stage
    out=stage(n)/'cinema'/edition/(label+'.png')
    prompt=home/'stills'/('k'+str(n))/edition/(label+'.txt')
    if out.exists() or prompt.exists():raise FileExistsError(prompt)
    out.parent.mkdir(parents=True,exist_ok=True);prompt.parent.mkdir(parents=True,exist_ok=True)
    files=[]
    lead='独立的电影特效美术定帧，一张横幅 16:9 无字真人武侠奇幻电影画面。真实摄影与高级物理合成，严谨的空间和材质，画面满幅。'
    if actor:
        files=[identity/'identity.png',identity/'X48B_views.png']
        lead+='图一和图二是本剧虚构成年男主的身份及全身定妆，年轻、清瘦结实、眉目与发际线一致，额前散发，高马尾系米白棉带。米麻短褐，交领深色压边，毛边短袖下露米白内袖，深褐缠臂与宽腰封，结和一长一短两根带尾落在本人右前侧，下摆到膝上，深裤、绑腿和布靴。'
    if pose:
        files.append(Path(pose))
        lead+=f'图{len(files)}是动作空间标定图，严格匹配相机俯仰、画幅比例、画内人数、位置、人体关节、手势方向与道具运动。把每个人都拍成有重量的真实演员，只取几何关系，不继承标定图的白模外观、游戏风格或脸。'
    if refs:files.extend(refs)
    prompt.write_text(lead+'\n'+reference+'\n'+description+'\n真实皮肤与发丝、织物应力与毛边，光比受控，主体边缘有环境遮挡和自然回光。保留暗部层次。不画字幕、箭头、水印、分栏、边框和文字。',encoding='utf8')
    assert len(files)<=5 and all(x.is_file() for x in files),files
    argv=[sys.executable,'tools/codex_image.py','--out',str(out.relative_to(base)),'--prompt-file',str(prompt.relative_to(base))]
    for image in files:argv+=['--ref',str(image.relative_to(base))]
    receipt=prompt.with_suffix('.log')
    with receipt.open('x',encoding='utf8') as output:
        output.write(dt.datetime.now(dt.timezone.utc).isoformat()+'\n')
        for ref in files:output.write(sha(ref)+' '+ref.relative_to(base).as_posix()+'\n')
        output.flush()
        print(n,edition,label,'→',out,flush=True)
        rc=subprocess.run(argv,stdout=output,stderr=subprocess.STDOUT).returncode
        output.write(f'\nrc={rc}\n')
        if out.exists():output.write(sha(out)+' '+out.name+'\n')
    print(receipt.read_text('utf8')[-500:],flush=True)
    if rc:raise RuntimeError(f'Confirm prior result before retry, receipt = {receipt}')
    from PIL import Image
    with Image.open(out)as im:im.load();print(im.size,sha(out))
    # Refresh the reader-facing catalogue from a fresh process at batch boundaries.
    # An older long-running photography job must not overwrite newer revision selections.
    return out
frost='雪后山道，落日低光从画面右后方勾出麻布纤维和发丝，背后是层叠暗青山壁和淡灰远雾，近处露出湿岩，薄雪与苔痕清楚，地面脚印压实。主角在右，朝左。左边对手是一名穿深灰蓝交领外衣、头缠蓝灰布巾、遮住下半脸的成年练武人，绝非男主的分身。保持两人全身、脚底接地、相距约三米。'
yu='男主前腿屈、后脚蹬地，身体转腰微压前倾，右臂平伸，食指中指并拢径直指向左，余指屈曲，左手收在腰侧，视线咬定对手，冷静有力。双手空。单体御剑的斜掠峰值，只有一柄细直双刃古剑的连续六道错位残像，六个剑格按图三一一放置，分成两列前后穿插，不能对称排阵。全都剑柄朝右上，锋尖朝左下，与水平线夹四十五度，最下方的一道已压至对手膝前，最高两道在他头顶右上。主剑实体冷银锻钢，细青铜护格和缠黑布的柄，另五道是通透的冷白银色速度残影，轮廓利落并留出间隙。微量沿刃贴合的冰青折射、细小流线和掠起的薄雪，剑光只映亮邻近袖口与巾布。强调速度与纵深，克制泛光，不画光束与魔法阵。男主与剑之间留有清楚负空间。'
if __name__=='__main__':
    make_image(1001,'g01','Wide_0103',home/'renders/chalk01/k1001/Wide_103.png',frost,yu)
