from redoVoice import *
# 让听者的疑问成为谎话的接缝。此处保留长枪和背后，让两次受伤的叙述仍有区别。
def pages(n,key,reason,style,words,origin):
 t=roles(n);src=rec/origin;dest=rec/key;assert get(src/'status.json')['state']=='failed'
 assert set(words).issubset(t['cues']);sig=get(src/'request.json')['request_id']
 raw='\n'.join(words.get(x,parts[x]['words']) for x in t['cues'])
 prompt='[无背景音乐，纯人声，无混响无音效，安静录音棚，单人近讲干声] ['+style+']\n'+raw
 out=dict(slate=t['slate'],role=t['role'],voice=t['voice'],cues=t['cues'],text=raw,changed_lines=words,origin=sig,decision=reason,model=voice,request_id=audio_request_id(voice,prompt,1,t['options']))
 if (dest/'slate.json').exists():assert get(dest/'slate.json')==out
 else:dump(dest/'slate.json',out)
 send('record/'+key,prompt,opt=t['options'])
changes=json.loads('{"e27_1":"杨爷……没了。是官兵。","e29_1":"我看得真切。官军的长枪，从他背后来的。","d13_1":"再不出来，这火可就收不住了！"}')
pages(81,'u081','原对白两次未通过服务审核，改含蓄的报丧和证词。保留认人的三点与长枪说辞。','年轻公子与刚醒来的女子低声交谈。第一句关切，第二句不忍说下去，在“没了”之后有个小停顿，第三句报相貌时语速快，最后一句压低声音，说得非常肯定，语速自然。普通话。',{k:v for k,v in changes.items() if k.startswith('e')},'r081')
time.sleep(6)
pages(90,'u090','未过服务审核。将威吓改为眼看火要失控时的警告。','年轻军士隔着院墙高喊，急切，有气势，喊得快，普通话。',{'d13_1':changes['d13_1']},'d090')
time.sleep(6)
line(91,'r091','尾句听似不需要。要让听者明白是客人特地嘱咐，不许有一根红线。','青年店小二，声音殷勤，向眼前的客人交代衣物的来历。前半句急快，后半句压低嗓子。“不许有”三个字说清楚，念完稍停。',None,'娘子，相公一早买来的。\n说要素的，连一根红线也不许有。','d091')
listen('p075')
