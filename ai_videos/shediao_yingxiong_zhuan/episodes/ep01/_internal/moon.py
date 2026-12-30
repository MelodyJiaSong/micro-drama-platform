from retake import *
def fix(n):
 root=V/f'{n:03}'
 if (root/'direction_3.txt').exists():return
 text='以图1为唯一底图，原画构图和人物动作、比例、服装、表情、手中器物、画面中物体位置光线都保持完全一致，局部调整夜空一处连续性问题。把天上的满月改为右边发亮的一弯细小残月，参考图2天空。不要出现第二个月亮，不要照搬图2人物。横向16:9，独幅高清实景电影摄影。'
 f=root/'direction_3.txt';f.write_text(text,'utf8')
 argv=[sys.executable,'tools/codex_image.py','--out',(root/'still_3.png').relative_to(R).as_posix(),'--prompt-file',f.relative_to(R).as_posix()]
 for path in [root/'still_2.png',V/'015/still_2.png']:argv+=['--ref',path.relative_to(R).as_posix()]
 with (root/'result_3.log').open('wb')as log:p=sp.run(argv,cwd=R,stdout=log,stderr=log)
 print(n,p.returncode,flush=True)
with cf.ThreadPoolExecutor(2)as pool:list(pool.map(fix,[11,12]))