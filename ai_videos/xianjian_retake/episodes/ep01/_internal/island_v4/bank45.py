from airboards import *
s='''横幅16:9四个真人电影分镜头，精确等分左右上下四格，边到边没有边框、文字、拼贴边、字幕。第一张照片为男主角的米衣束发造型与五官。第二张图左上角是外衫和发簪的样子以及河岸环境，全片只出现男主一人。清晨的古装剧情片，一场春风忽起，石路左边，桃花树下泉水在右，有一个低矮树桩立在小径上。一件靛蓝传统提花比甲放在桩上，别着浅蓝细腰绦和一枚白花簪。左上画面，特写强风掀起树桩上的比甲下摆，桃花瓣飞起，白花簪留在原处。右上，男主背向泉水，低头，双手接住从桩上滑下的蓝衣，黑色窄护腕。左下，放回了外衫，手刚刚离开，画面焦点安稳在靛蓝色比甲和白色花簪上。右下，男主侧身向左，空手拱手焦急地请求帮助，眼眶不红，背后的水面虚化。清透光影，电影质感。'''
f=out/'breeze.png';q=out/'breeze.txt';q.write_text(s,'utf8')
with f.with_suffix('.log').open('x',encoding='utf8')as lg:
 r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(f),'--prompt-file',rel(q),'--ref',rel(hero),'--ref',rel(out/'water.png')],stdout=lg,stderr=subprocess.STDOUT)
 print(r.returncode,f.exists())
