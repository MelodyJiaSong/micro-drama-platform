from common111 import *
from audience111 import review
def panel(clip,name,ids,width=255,cols=4):
 sel='+'.join(f'eq(n,{i})'for i in ids);rows=(len(ids)+cols-1)//cols
 vf=f"select='{sel}',scale={width}:-2,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='%{{pts\\:flt}}':fontsize=13:x=2:y=2:box=1:boxcolor=black:fontcolor=white,tile={cols}x{rows}"
 sp.run(['ffmpeg','-v','error','-nostdin','-y','-threads','3','-i',clip,'-vf',vf,'-frames:v','1','-q:v','2',W/name],check=True)
if 'rush'in sys.argv:
 pic=W/'rush.jpg'
 panel(W/'G09B/fixed.mp4',pic.name,list(range(0,96,3)),261)
 review('take',W/'G09B/video.json','独立审看。仅看三张附件，不使用工具。第一张图新素材，第二张图旧版，需要将旧87秒起原地转圈到90秒的段落局部替换，第三张是原作起风。人物在左妖在右，判断第一张哪几秒值得用来交代叶妖固定根部、挺起送叶、风柱逼近，能否剪回老版90秒正面硬挡。允许局部取用；不要把没看到的当作完成。给实际剪辑建议和主要风险。通过或退回开头，1–5分，180字。',[pic,V/'spin.jpg',V/'spell.jpg'])
if 'review'in sys.argv:
 m=W/'wind-match.mp4'
 panel(m,'spell-match.jpg',[2050,2066,2080,2086,2088,2089,2092,2096,2100,2104,2108,2112,2116,2120,2124,2128,2132,2136,2140,2144,2148,2152,2156,2159,2160,2163,2171,2178,2186,2191,2195,2201],259)
 panel(m,'hit-match.jpg',[2264,2284,2290,2300,2309,2312,2316,2321,2325,2328,2336,2343,2350,2353,2354,2355,2356,2357,2358,2359,2361,2364,2369,2375,2382,2388,2393,2398,2402,2410,2422,2436],259)
 review('cut',W/'final.json','独立检查这两段成片实际帧。无需调用工具，图一看挡鞭之后有无原地转圈、动作与下镜方向、能否理解风咒；图二看跳劈和横斩两次进攻后大妖究竟怎样消失，是否仍有金光。指出最明显的穿帮或跳切。图二在横斩近景与全景的实际剪点前后取了连续六帧，留意刀尖行进方向和动作是否重复。只根据画面，不评声音。是否可供观众复审？通过或退回开头，1–5分，220字。',[W/'spell-match.jpg',W/'hit-match.jpg'])
