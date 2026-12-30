"""按听审单补个别台词，使用相同的角色音色。逐次记录初录文件与原因。"""
from dry import *
def line(n,key,reason,style,ids=None,say=None,origin=None,text=None):
 t=roles(n);c=t['cues'] if ids is None else [t['cues'][j]for j in ids]
 src=rec/(origin or label(n));dest=rec/key
 failed=src/'status.json'
 if not(src/'actual.json').is_file():assert failed.is_file()and get(failed)['state']=='failed'
 sig=get(src/'request.json')['request_id']
 raw='\n'.join(parts[x]['words']for x in c)
 words=say or raw
 prompt=text or ('[无背景音乐，纯人声，无混响无音效，安静录音棚，单人近讲干声] ['+style+']\n'+words)
 assert len(prompt)>3 and prompt!=get(src/'request.json')['prompt']
 out=dict(slate=t['slate'],role=t['role'],voice=t['voice'],cues=c,text=raw,origin=sig,decision=reason,model=voice,request_id=audio_request_id(voice,prompt,1,t['options']))
 if (dest/'slate.json').exists():assert get(dest/'slate.json')==out
 else:dump(dest/'slate.json',out)
 send('record/'+key,prompt,opt=t['options'])
if __name__=='__main__':
 todo=[
 (19,'r019','第一次漏掉“烫”和“山东”，这会抹掉同乡相认的由头。','开口响亮，招呼掌柜。第二句先说自己的家乡，再说自己和大哥怎么认识。末句向老先生认真询问。自然，稍快，口齿清楚。'),
 (42,'r042','初录没有返回音频，改为日常的邻里问候和打趣，去掉多余的描述。','明朗的女声，喊邻居到家里吃饭，很热情，后一句带着笑意，语速稍快。'),
 (66,'r066','原录后半段慢，试更着急的连贯声线。','轻柔，克制，第一句先小心询问。忽然提高声音，急切地喊住对方，一口气把话说完，语速要快。'),
 (1,'r001','第一句即笑声，声音偏年轻。另录一次供比较。','有厚度、有沧桑感的老年说书人，声音有力，先高声发问，后面渐渐放轻。最后一句回应观众。中速。')]
 for args in todo:line(*args);time.sleep(7.)