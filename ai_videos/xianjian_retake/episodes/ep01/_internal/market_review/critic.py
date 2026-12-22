from plan5 import *
from viewer import ask
q=read(dest/'s7-s16.json')
paths=[];words=[];h=sha(dest/'s7-s16.json')[:9]
for n in ns:
 c='s'+str(n);items=[i for i in q['items']if i['chapter']==c];cues=[v for v in q['cues']if v['chapter']==c]
 paths.extend(root/y['image']for i in items for y in i['frames'])
 words.append(c+' '+str(sum(len(i['frames'])for i in items))+'格 '+ ' / '.join(i['title']+' '+i['subtitle']for i in items))
files=[]
for index in range(0,len(paths),30):
 name='ep02_market'+h+'_'+str(index)
 show(paths[index:index+30],name,244,138,5);f=b/(name+'.jpg')
 shutil.copy2(delta/f.name,f);files.append(f)
brief='你是唯一的独立观众。仅审第二集的完整图文有声分镜。第一集末，逍遥刚背着婶婶给醉汉喝完退酒，突然听到婶婶喊他。图按左到右、上到下，依次 30、30、30、21 格。角色卡注明卖菜老杨为中年妇人。下集路过酱摊、包子铺去码头，秀兰另有礼物约好以后再取。请以本集呈现能否理解这些铺垫为准。请检查能否读懂故事、人物动机、场间接戏、画面与对白、有没有必须修正的错误，尤其药铺、送粥和河岸收尾。这里只是图片和对白，不声称听过音轨或判断口型。不用工具、不访问工作目录。请先答通过或不通过，列明证据和需要修正的问题，限260字。\n'+'\n'.join(words)
tag='market_ep2_review_'+h
ask(tag,brief,files)
c=read(work/(tag+'.json'))
assert sha(root/c['evidence'])==c['source']
for r,f in read(root/c['evidence'])['refs'].items():assert sha(root/r)==f
save(b/'review.json',dict(report=c,binding=sha(dest/'s7-s16.json')))

