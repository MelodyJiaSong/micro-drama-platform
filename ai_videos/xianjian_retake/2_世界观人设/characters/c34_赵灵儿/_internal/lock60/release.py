from publish import *
from urllib.parse import urlparse,parse_qs
def verify():
 v4=read(a/'validated1_10.json');report=[];alluses=[]
 for n in range(1,11):
  mf=new(n)/'audio_preview.json';m=read(mf)
  original=read(board(n)/'audio_preview.json')
  chk=read(w/f'web{n}.json');full=read(w/f'through{n}.json')
  uses=read(w/f'uses{n}.json')
  assert sha(mf)==chk['digest']==full['sha']
  assert sha(m['audio'])==v4[n-1]['sound']==sha(original['audio'])
  for k in ['cues','duration','chapters']:assert m[k]==original[k]
  assert len(full['images'])==v4[n-1]['frames']
  assert len(m['items'])==v4[n-1]['shots']
  for r,t in zip(m['items'],original['items']):
   assert [r[k]for k in ('chapter','shot','t','end')]==[t[k] for k in ('chapter','shot','t','end')]
   assert [f['t']for f in r['frames']]==[f['t']for f in t['frames']]
   for q in r.get('referencePacks',[]):
    for x in q['images']:
     assert Path(x['path']).exists(),x
     if x['path']==rel(sheet):assert x['mtime']==stamp(sheet)
  for s in m['navigation']:
   if 'episode-preview' in s['href']:
    urlpath=parse_qs(urlparse(s['href']).query)['path'][0]
    assert (Path(urlpath)/'audio_preview.json').exists() and '_arc_v5'in urlpath
  alluses.extend(x[3]for x in uses)
  report.append(dict(ep=n,manifest=sha(mf),sound=sha(m['audio']),scenes=len(m['chapters']),shots=len(m['items']),frames=len(full['images']),seconds=m['duration'],dialogue=v4[n-1]['dialogue'],changes=len(uses),unique=len(set(x[3]for x in uses))))
  print(n,report[-1]['changes'],report[-1]['frames'],flush=True)
 assert set(alluses)==set(chosen)
 total={k:sum(r[k]for r in report)for k in ('scenes','shots','frames','seconds','dialogue','changes','unique')}
 print(total)
 assert total['frames']==808 and total['dialogue']==604
 audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
 events=[json.loads(v) for v in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'lock60' in v]
 for k in ['front','side','back']+[f'b{j:02}'for j in range(23)]:
  f=w/(k+'.png')
  ev=[x for x in events if Path(x['target'])==f]
  assert ev[0]['event']=='request' and ev[-1]['event']=='result' and ev[0]['request_id']==ev[-1]['request_id'] and ev[-1]['response']['returncode']==0,k
  assert ev[0]['request']['references'][0]['sha256']==sha(src)
  if k[1:].isdigit():assert [q['sha256']for q in ev[0]['request']['references'][1:]]==[sha(rows[i]['image'])for i in groups[int(k[1:])]]
 save(w/'release.json',dict(version=5,episodes=report,totals=total,source=sha(src),images={str(i):sha(get(i)) for i in chosen},checks='逐格查看四联原图。浏览器逐帧定位并解码，分场跳转及音频起播，音频与 v4 SHA 一致。未重新逐句听审或转写。'))
 return total
def live(t):
 nd=read(nav)
 for s in nd['scenePreviews']:s['path']=s['path'].replace('_arc_v4','_arc_v5')
 assert sum(r['path'].endswith('_arc_v5') for r in nd['scenePreviews'])==10
 commit(nav,nd)
 put(castweb,w/'cast.html')
 f=d/'README.md';body=f.read_text(encoding='utf8')
 if '故事板 v5' not in body:
  head=body.split('\n')[2].replace('ep01_arc_v4','ep01_arc_v5').replace('故事板 v4','故事板 v5').replace('604 句对白已配音，保留原游戏场次与逐镜定位。','赵灵儿定版 ZL60。十集沿用 v4 原声轨与场镜定位。')
  body=body.replace('\n\n**[从 EP01',f'\n\n{head}\n\n**旧版 v4**\n\n**[从 EP01',1)
  body=body.replace('赵灵儿 ZL10','赵灵儿 ZL60').replace('灵儿的 ZL10 原版有 7 秒竖屏转身试镜，用原声样作声音参考。','灵儿采用 ZL60 定版原照和正侧背三视图，ZL10 的转身试镜仅供历史对照。')
  put(f,body)
 f=ep/'README.md';body=f.read_text(encoding='utf8')
 if '故事板 v5' not in body:
  old=body[body.index('**故事板 v4'):body.index('## 旧版对照 · v3')]
  head=old.split('**核对范围**')[0].replace('故事板 v4','故事板 v5').replace('_arc_v4','_arc_v5').replace('cast_v4.zip','cast_v5.zip')
  head+=f"""**赵灵儿 · ZL60**　[人物卡]({host}/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c34)包含定妆照、全身三视图和仙灵岛剧照。EP03 的 S40 是雷下初见，EP04 的 S44 是神殿问话。EP03–10 共重绘 {t['unique']} 张故事板图，用在 {t['changes']} 个画面位置。纯背影和不见五官的远景沿用原画。旧版转身试镜为 ZL10。

**核对范围**　十集均实测起播、场次跳转和逐镜定位，共检查 808 个画面位置。保留 v4 配音、时长与字幕，音轨逐集校验一致，未重新逐句听审。故事板供导演审看。

## 旧版对照 · v4

"""
  put(f,body.replace(old,head+old,1))
if __name__=='__main__':
 totals=verify()
 if 'live' in sys.argv:live(totals)
