from pathlib import Path
import json,os,sys,subprocess,concurrent.futures
here=Path(__file__).resolve().parent
root=here.parents[5]
os.chdir(root)
ep=here.parents[1].relative_to(root)
d=here.parents[3].relative_to(root)
assets=next(d.glob('2_*'))
stage=here/'sheets'
stage.mkdir(exist_ok=True)
def ref(k):
    if k.startswith('g'):return next((d/f'0_research/game_capture/_internal/G{int(k[1:]):03}/r01').glob('pos01.png'),next((d/f'0_research/game_capture/_internal/G{int(k[1:]):03}/r01').glob('*.png')))
    if k.startswith('b'):return next(assets.glob('background/*/bg'+k[1:]+'_*/bg*.png'))
    if k.isdigit():return next(assets.glob('characters/c'+k+'_*/views/*front.png'))
    return next(assets.glob('background/xianling/palace_v3/'+k+'/*.png'))
def run(row):
    name,keys,cast,shots=row.split('|')
    assert len(shots.split('；'))==9,name
    path=stage/f'{name}.png'
    if path.exists():return
    log=stage/(name+'.log')
    if log.exists():return
    args=[sys.executable,'tools/codex_image.py','--out',str(path.relative_to(root)),'--prompt-file',str((stage/f'{name}.txt').relative_to(root))]
    for k in keys.split():args+=['--ref',str(ref(k))]
    prompt='横向16:9电影故事板母版，严格等大三行三列，共九幅不同的横版16:9镜头，每格独立铺满。无缝九宫格，切线在宽和高的三分之一、三分之二，绝无边框、标题、数字、字幕、水印、界面或可读文字。九格都是精细写实的古装武侠电影剧照，真人演员演绎，胶片质地，江南实景光线，天然皮肤与有纹理的布料，精致自然，统一面孔服饰，眼神有戏。参考图按顺序为'+cast+'。角色服装发型严格参照各自定妆。人物比例自然，单人反应和双人对切都有，避免遮挡和手臂错接，手部动作简洁。每格只表现一瞬，按行阅读：'+shots
    (stage/f'{name}.txt').write_text(prompt,encoding='utf8')
    with log.open('x',encoding='utf8') as out:
        r=subprocess.run(args,stdout=out,stderr=subprocess.STDOUT)
    print(name,r.returncode,path.exists(),flush=True)
if __name__=='__main__':
    rows=(here/sys.argv[1]).read_text(encoding='utf8').strip().splitlines()
    with concurrent.futures.ThreadPoolExecutor(max_workers=int(sys.argv[2])) as pool:list(pool.map(run,rows))
