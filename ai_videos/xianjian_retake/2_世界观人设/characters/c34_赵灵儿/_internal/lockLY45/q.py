from boards import *
print('prompts', list(read(pp)),read(pp).get('source_revision'),list(read(pp)['content']['scenes'][-1]))
print('texts',collections.Counter(v for x in read(pp)['content']['scenes'] for h in x.get('groups',[])+x.get('shots',[])for v in re.findall('.{0,5}(?:蓝衣|白裤|长比甲|衣裙|白裙|宝蓝|长裙|灵儿定妆|短比甲).{0,9}',h.get('text',''))).most_common(16))
s=(p/'arc_v4_cast/index.html').read_text(encoding='utf8');print(s[s.index('<article id="c34"'):].split('</article>')[0][:760])
print('sheets',str(read(old(3)/'audio_preview.json')['notes'])[:460])
print('ref',read(ep/'_internal/reference_use.json')['assets'][rel(li/'赵灵儿表情对照第七轮/ZL75.png')])
print('zipdates',[r['file']for r in read(old(3)/'audio_preview.json')['downloads']])
print('mtime',[(s.name,datetime.datetime.fromtimestamp(s.stat().st_mtime))for s in [pp,nav,fp,sb]])
