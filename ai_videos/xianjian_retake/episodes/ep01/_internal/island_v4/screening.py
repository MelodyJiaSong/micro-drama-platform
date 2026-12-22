from scout import *
sys.path.insert(0,str(I.parent/'market_review/recut'))
import viewer
viewer.directory=R/'.audit/adhoc_agents/2026-12-22/ep03-island'
viewer.directory.mkdir(exist_ok=True,parents=True);viewer.work=I
txt=[];refs=[]
for n in ['ep03_rescue_v2','ep04_lotus_cinema','first_meeting_zl75']:
 q=rd(E/'previews'/n/'preview.json');ls=q['items'];txt.append(q['title']+' '+q['tagline']+q['sha256']+'\n'+'\n'.join(f"{x['t']:.2f} {x['detail']} {x.get('subtitle','')}"for x in ls))
 grid('cold_'+n,[(str(round(x['t'],2)),R/x['image'])for x in ls],6,210,119);refs.append(I/('cold_'+n+'.jpg'))
brief='你是唯一独立初看观众。仅按这次审看版的三段接续试剪、分镜表与抽帧判断叙事、表情、动作因果、天气和道具。列具体妨碍理解的点和时间。不要声称听过声音或看过连续视频。审看版允许白模、环境图、内心字幕和游戏小窗；只判断是否适合交用户看方案，不审正式出片。250字内给出结论与最重要发现。禁止调用工具。\n'+'\n'.join(txt)
tag='spar_'+hashlib.sha256(brief.encode()).hexdigest()[:11]
viewer.ask(tag,brief,refs)

