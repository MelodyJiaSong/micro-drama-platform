from context9 import *
q=read(rd/'precheck.json')
for f,h in q['refs'].items():assert sha(root/f)==h
brief='你是唯一独立观众。只审以下完整图文与对应参考，能否理解、是否愿意看下去，关注补拍与已有对白、空间、动作是否矛盾。只据材料给出通过或不通过、确证的必改项及依据。限300字。不要使用工具，不要读写文件。不声称看过成片。\n'+q['brief']
tag='ep02_inserts_'+sha(rd/'precheck.json')[:12]
ask(tag,brief,[root/f for f in q['images']])
save(rd/'viewer.json',read(work/(tag+'.json')))
