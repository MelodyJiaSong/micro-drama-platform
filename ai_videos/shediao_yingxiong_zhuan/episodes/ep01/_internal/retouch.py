from retake import *
def extra(n,reason,keys):
 root=V/f'{n:03}';root.mkdir(exist_ok=True);out=root/'pickup.png';p=root/'pickup.txt'
 if p.exists():return
 p.write_text('南宋江南古装电影原创虚构演员，横向16:9真实高清电影摄影，独幅，无标题无文字无边框，胶片质感，镜头取景与前后参考图相同色调；'+reason,'utf8')
 argv=[sys.executable,'tools/codex_image.py','--out',out.relative_to(R).as_posix(),'--prompt-file',p.relative_to(R).as_posix()]
 for k in keys:argv+=['--ref',(V/f'{k:03}'/'still.png').relative_to(R).as_posix()]
 print('pickup',n,flush=True)
 with (root/'pickup.log').open('wb')as log:sp.run(argv,cwd=R,stdout=log,stderr=log)
 print(n,out.exists(),flush=True)
def do(n):
 if n==31:extra(n,'空镜，不出现人物。两道平行的浅浅拖痕逐渐拐弯，横穿薄雪，通往柴房微亮的旧木门。镜头贴积雪拍，左侧木门旁靠着刚用过的简朴木板与一双湿布鞋，檐下提灯轻晃，暖黄光映在雪面。', [29,33])
 elif n==18:change(n,'图2左侧身穿深蓝粗布和深色毛皮大领的青年杨铁心才是图1左边前景人物，改成图2青年，图1道人与构图不动。此处是门外大雪，室内壁炉暖光。',[19])
 elif n==32:change(n,'图2为两位演员的上一镜，务必去掉青年头上的白色毛帽和耳罩，恢复图2深蓝袍、束发和清俊脸庞，仍在右边端碗。保持图1柴房及递碗角度。',[30])
 elif n==35:change(n,'根据图2全景，一模一样的夜间火势和橙色火光，地面是初春湿泥，屋檐是点着火的茅草。不要积雪，保留画面人物及手势兵器。',[34])
 elif n in (27,28):change(n,'只调整背景和光线，按照图2的简朴屋内，门外是夜幕下白茫茫积雪。屋里油灯暖光和木格窗，完全没有绿树。保留人物、握手或剑的原有构图。',[26])
with cf.ThreadPoolExecutor(2)as pool:list(pool.map(do,[31,32,35,28,27,18]))