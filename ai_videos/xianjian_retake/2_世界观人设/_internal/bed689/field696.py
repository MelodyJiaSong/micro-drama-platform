"""针对其他场景或实勘空白处。沿用同一个只读审查器和回放接口，仅替换入口、走查问题和送审范围。"""
from pathlib import Path
raw=Path(__file__).with_name('challenge.py').read_text('utf-8-sig')
raw=raw[:raw.index("store=rev.")] + '''config=load(source/'field.json')
location=config['identity'];room_map=config['map'];warmup=config.get('warmup',[])
ckpt=d/config['checkpoint'];assert ckpt.is_file() and ckpt.resolve().is_relative_to(d) and sha(ckpt)==config["sha"]
store=False;guest=True;roomnames={True:config["label"]}
''' + raw[raw.index('review=root/'):];raw=raw.replace("maps=(2,3,4,5) if str(index).startswith('4') else (room_map,)","maps=tuple(range(512))")
raw=raw[:raw.index('def audit():')] + r'''def audit():
 tag='blind_'+rev+'_start'
 if not(resuming and (w/'game'/tag/'walk.json').exists()):run(tag,[],checkpoint=ckpt,warmup=warmup,maps=(room_map,))
 point=load(w/'game'/tag/'walk.json')[0]
 assert point['map']==room_map
 intro=f"你是唯一的独立验收员，独立走访 {roomnames[guest]}，审查本剧静态实景改编的空间与陈设。先自己操作本机 PAL98 原游戏，按自己想验证的问题设计路线。不要读取其他资料或调用工具。这里唯一的交互是你发按键，我通过原引擎执行后给你返回实际停步位置和截图。每轮从同一存档起点出发，地图 {room_map}，坐标 ({point['u']},{point['v']})，每轮的组与组是连续按键，0 左下 v+，1 左上 u-，2 右上 v-，3 右下 u+，碰壁停留，传送自动处理。请一行给出 KEYS 加空格后跟 6 至 10 组以空格隔开的方向数字，每组 1 至 9 个按键。每组结束截图。正文再简短写验证意图，不加代码围栏。"+config.get("route","")
 task=turn(0,intro,[w/'game'/tag/'00.png'])
 for i,q in enumerate(('换个方向，验证另一侧细节与通路。','再查未证实的数量、比例与遮挡。','找最有疑点的地方再试一次，验证空间关系和进出方向。','请独立总结四次走查能证实和不能证实的物件、布局、比例、走位与细节，逐条注明哪一轮哪张图为证据。不要给最终结论，之后才能见候选。')):
  text,images=play(i+1,task)
  task=turn(i+1 if i!=3 else '3b',text+'。'+q+('注意每次都从最初起点重开。请按 KEYS 约定输出。' if i!=3 else ''),images)
 files=bundle()
''' + raw[raw.index(" evidence=source/"):]
raw=raw.replace("反映四次实操，其中一次是离开房间走到相邻空间。","反映自己四次实操的成果；证据不足的结论要列明。").replace("checkpoint=sha(ckpt),game=","checkpoint=sha(ckpt),field=sha(source/'field.json'),game=")
exec(compile(raw,str(Path(__file__).with_name('challenge.py')),'exec'))
