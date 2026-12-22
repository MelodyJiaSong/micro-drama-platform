from screen import *
for i,line in {4:'怎么还不送吃的过来？',5:'这房间蛮舒服的。',6:'我只想讨些酒喝。',45:'他真的把剑吞了吗？',51:'林家才办过绣球选亲。',64:'在下太湖帮赵海！',69:'这男的下盘不稳。',71:'小姐在后花园赏月。'}.items():
 if i==64:line='我是巨鲸帮的赵海！'
 f=screen/f'c{i}.json'
 if not f.exists():continue
 a=read(f)
 if a['line']==line:continue
 old=a['line'];a['line']=line;a['prompt']=a['prompt'].replace(old,line)
 save(f,a)
 if i>40:
  c=actor(i);card=c/(c.name+'.md')
  card.write_text(card.read_text('utf8').replace(old,line),encoding='utf8')
