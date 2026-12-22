from examples import cases
from scout import *
p=E/'EP03-eval.md';text=['# 剧本和分镜检查 · 5 个独立示例','','每项只检查提示词里明确写下的要求。两段文字互相冲突才判错，没交代的事不能猜。生成后演员实际做了什么，要另看画面。','']
for j,q in enumerate(cases,47):
 k='TC-%04d'%j
 z=R/'ai_videos/_internal/eval_cases'/q['key'];g=rd(z/'guide.json')
 text+=['## '+k+'　'+g['title'],'',g['inputs'],'','**问题**　'+g['problem'],'','**修改前**　'+rd(z/'before/input.json')['text'],'','**修改后**　'+rd(z/'after/input.json')['text'],'','**期望**　'+g['expectations'][0],'','**评分**　'+g['focus']+'符合得 100 分，明确冲突得 0 分。','','**不判错的情况**　'+g['expectations'][1],'','[打开在线用例](http://localhost:8766/evals/dataset/'+k+') · [本地独立素材包](../../../../ai_videos/_internal/eval_cases/'+q['key']+'/case.zip)','']
p.write_text('\n'.join(text),'utf8')
src=(I/'clickcases.py').read_text('utf8').replace('127.0.0.1','localhost').replace('clickcases.json','clicklocalhost.json').replace('url+id','url+id+"?v=5"').replace("pg.url.endswith(id)","pg.url.split('?')[0].endswith(id)")
exec(src)
