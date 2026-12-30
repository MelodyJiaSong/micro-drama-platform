from inkplay import *
from axisplan import viewer
viewer.directory=R/'.audit/adhoc_agents/2026-12-23/forest-board';viewer.work=U;viewer.directory.mkdir(exist_ok=True,parents=True)
viewer.ask('grove','你是本次唯一独立冷观众。每行由左至右，顺序看完这组纯故事板审看稿。谁先发现谁？攻击和反应读得懂吗？有无影响理解、节奏与连续性的必改项？分镜是静态的。短评给出证据，250字内。不调用工具，不派任务。以下是台词和各格时间。只评所给图文，不能声称看过连续视频或听过音轨。'+str(words)+str([(r['id'], round(r['t'],2)) for r in items]),[U/'all.jpg'])
