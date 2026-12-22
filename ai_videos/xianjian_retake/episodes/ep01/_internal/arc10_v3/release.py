from menu import *
def sets():
    panels=read(w/'panels.json')
    if 'sets' not in panels:
        panels['sets']=cuts('sets')
        save(w/'panels.json',panels)
def update_part(n):
    manifest=board(n)/'audio_preview.json'
    a=read(manifest)
    for r in a['cues']:
        if int(r['chapter'][1:])>=48:
            if r['text']=='一饮尽江河，再饮吞日月。':r['text']='千杯醉不倒，唯我酒剑仙！'
            if not r['text'].startswith(r['who']+'　'):r['text']=r['who']+'　'+r['text']
    for i in a['items']:
        if int(i['chapter'][1:])<48:continue
        if i['image'].endswith('k851.png'):
            i['subtitle']='李大娘：去吧……路上小心。'
            if not any(c['chapter']==i['chapter'] and c['shot']==i['shot'] for c in a['cues']):
                a['cues'].append(dict(t=i['t']+.1,end=i['end']-.1,chapter=i['chapter'],shot=i['shot'],who='李大娘',text='李大娘　去吧……路上小心。'))
                a['cues'].sort(key=lambda c:c['t'])
        i['subtitle']=i['subtitle'].replace('一饮尽江河，再饮吞日月。','千杯醉不倒，唯我酒剑仙！')
        if i['title'].endswith('承让') and i['chapter']=='s114':i['detail']=i['note']='逍遥抱拳谢过乡亲，以为旧账到此就算两清。'
        if i['chapter']=='s114' and i['image'].endswith('d1138.png'):i['title']=i['shot']+' · 胜负已分'
        if i['image'].endswith('b899.png'):i['detail']=i['note']='月如执剑进逼。两人交手省略，只留交手前后同一棵树的位置。'
        if i['image'].endswith('c1089.png'):i['detail']=i['note']='晨光照进客房，听说能逛苏州，灵儿马上坐了起来。'
        if i['image'].endswith('a773.png'):i['title']=i['shot']+' · 她说不走'
        if i['image'].endswith('a836.png'):i['detail']=i['note']='蓝布摊开，手卷、旧剑、绣花鞋、玉镯与铜钱第一次同框。'
        if i['image'].endswith('a775.png'):i['detail']=i['note']='十里坡的蜂巢落到脚下，和第五集拾取的道具呼应。'
        if i['image'].endswith('a809.png'):i['detail']=i['note']='大娘领着灵儿沿回廊远去，逍遥独自留在门口。'
        if i['image'].endswith('c1009.png'):i['detail']=i['note']='银钗映到灵儿脸旁，逍遥买下了它。'
        if i['image'].endswith('h739.png'):i['detail']=i['note']='墓旁两个人隔着一小步，灵儿跪下，逍遥站在她身后。'
        if i['image'].endswith('k952.png'):i['detail']=i['note']='他倒在地上还想装得轻松，等月如走远才说实话。'
        pack1=i['referencePacks'][0]
        selected=[int(Path(r['path']).stem[-1]) for r in pack1['images'] if Path(r['path']).stem.startswith('places')]
        g=int(i['chapter'][1:])
        if g==96:selected=[2,3]
        if g==105:selected=[4]
        if g==102:selected=[6]
        if g in (106,107):selected=[5]
        for j in selected:
            f=img('sets'+str(j))
            if not any(r['path']==f.as_posix() for r in pack1['images']):
                pack1['images'].append(dict(tag='@图片'+str(len(pack1['images'])+1),path=f.as_posix(),name=places[j-1]+'空景',role='无人场景',mtime=int(f.stat().st_mtime*1000)))
    save(manifest,a)
    update(n)
def labels():
    records=[]
    for s in read(navfile)['scenePreviews']:
        if not re.fullmatch(r's\d+',s['id']):continue
        f=Path(s['path'])/'audio_preview.json'
        a=read(f)
        r,=a['chapters']
        b=r['title']
        after=re.sub('^第 *[0-9]+ *集',f"第{int(s['part'][2:])}集",b)
        if after==b:continue
        raw=f.read_bytes()
        assert raw.count(b.encode())==1
        records.append(dict(file=f.as_posix(),old=b,new=after,original=sha(f)))
        f.write_bytes(raw.replace(b.encode(),after.encode()))
        r['title']=after
        assert read(f)==a
    if records:save(w/'labels.json',records)
def gallery():
    top=p/'arc_v3_assets'
    dest=board(7)/'art_v3.zip'
    with ZipFile(dest,'w',ZIP_STORED) as z:
        for k,label,ns in [('props','道具',props),('places','场景调度',places),('sets','空景',places)]:
            for j,name in enumerate(ns,1):z.write(img(k+str(j)),f'{label}/{j:02}_{name}.png')
        for name in ['bag02','grove02','canal02','ring03','moon02']:
            for f in (scout/name).glob('p*.png'):z.write(f,f'PAL98/{name}/{f.name}')
            z.write(scout/name/'record.json',f'PAL98/{name}/record.json')
    manifest=board(7)/'audio_preview.json'
    a=read(manifest)
    a['downloads'].append(dict(label='下载道具、场景与实机考据',file=dest.name))
    save(manifest,a)
    f=w/'ep07.json';save(f,dict(read(f),manifest=sha(manifest)))
if __name__=='__main__':
    sets()
    for n in range(4,11):update_part(n)
    gallery()
    labels()
