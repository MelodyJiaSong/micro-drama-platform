from guardbase import *
b=read(L/'brief.json');p=read(L/'proposal.json');assert b['source']==sha(L/'proposal.json')
viewer.directory=root/'.audit/adhoc_agents/2026-12-23/grove-guard-6b2303c9d74d';viewer.directory.mkdir(exist_ok=True,parents=True);viewer.work=L
brief=b['question']+'\n'+b['context']+'\n只审拍摄稿和图，图片顺序为定妆资产总览、白模与前后文节选、六次格挡动作各两个时刻。未拍摄。不要执行工具或读写任何文件。仅中文约三百字。\n'+'\n\n'.join(x['prompt']for x in p.values())
save(L/'dispatch_request.json',dict(question=brief,brief=sha(L/'brief.json'),proposal=sha(L/'proposal.json')))
viewer.ask('check',brief,[loc/'assets.jpg',W/'editor.jpg',W/'guards.jpg'])
