"""第一回 135–141 行。公文要看礼单，交友只看身手。新写的两句随同 b07 分工，录音沿用演员的音色。"""
from dry import *
from pathlib import Path
def banquet():
 orig=Path.home()/'Downloads'/'射雕英雄传.txt'
 assert sha(orig)=='2f67e3ca7b523f384cc608cd949efb3169611cdc6627dc9e9cb9ba0da503557a'
 paras=orig.read_text('gb18030').splitlines()
 assert all(w in paras[136]for w in ['公文','宰相','并献'])
 assert '好汉' in paras[140]
 t=roles(23);role=t['role'];assert role=='杨铁心'
 words={'b06_1':'韩宰相看公文，还得先看礼单？','b08_1':'好身手！这碗酒，我敬这条好汉！'}
 raw='\n'.join(words[j]for j in t['cues'])
 prompt='[干净录音棚人声，无混响，无背景音乐，无音效，纯普通话对白] [二十五岁的青年猎户，冬天屋里烫着酒，跟面前的结义哥哥谈天。头一句从哥哥那儿听来一件新鲜事，略带讥笑地反问。接着忽然眼睛一亮，朗声喝彩，端起碗笑着说道。语速轻快，两句各三秒，中间停半秒。]\n'+raw
 delta=dict(slate='宴客·礼单与酒碗',role=role,voice=t['voice'],cues=t['cues'],text=raw,changed_lines=words,
 decision='第135–141行。去掉重复的酒店空镜解说，让青年先笑朝廷以礼取人，随即为只见一面的好汉举碗。将官场铺垫带到后面段天德收钱一场。',basis=[135,137,139,141],book=sha(orig),model=voice,request_id=audio_request_id(voice,prompt,1,t['options']))
 key='banquet';out=rec/key/'slate.json'
 if out.is_file():assert get(out)==delta
 else:dump(out,delta)
 send('record/'+key,prompt,opt=t['options'])
if __name__=='__main__':
 banquet()
 listen('r089')
