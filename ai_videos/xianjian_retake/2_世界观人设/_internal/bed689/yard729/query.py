import pathlib,json,re,collections
e=pathlib.Path(__file__).parent
q=json.loads((e/'yuhang.json').read_text('utf8'))
o=q['objects'];matches=collections.defaultdict(list)
for k,v in o.items():
 if any(s in k for s in '井桶盆屋茅洗衣旗牌幌') or '院' in k or '门首' in k or '正门' in k:
    if v[0][1]>1:continue
    a=re.sub(r'[0-9.-]+','',k)
    matches[a].append(k)
for key,rows in matches.items():
 k=rows[0]
 print(len(rows),k,o[k][:2])
