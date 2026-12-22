from shared import *
def get_pack(key,kind):
    folder=path_for(key)
    man=read(folder/'manifest.json')
    assert man['key']==key
    images=[]
    for r in man['refs']:
        if r['kind']!='image':continue
        t=folder/r['upload']
        images.append(dict(path=rel(t),tag=r['tag'],name=r['key'].split('_',1)[-1],role=r['role'],mtime=int(t.stat().st_mtime*1000)))
    return dict(key=key,kind=kind,images=images)
def labels():
    fp=folders()[2]
    app=read(work/'applied.json')
    assert sha(fp)==app[rel(fp)]
    board=read(fp)
    groups=0
    for sc,card in zip(read(ep/'prompts.json')['content']['scenes'],board['scenes'][:6],strict=True):
        assert sc['id']==card['id']
        index={k:g['id'] for g in sc['groups'] for k in g['shots']}
        groups+=len(sc['groups'])
        for st in card['shots']:
            key='ep1_'+sc['id']+'_'+st['id']
            st.update(reviewOnly=True,generationPacks=[get_pack(index[key],'main'),get_pack(key,'cover')])
            for ii in st.get('inserts',[]):ii['reviewOnly']=True
    fp.write_text(json.dumps(board,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8',newline='\n')
    shutil.copyfile(fp,work/'candidate/storyboard/storyboard.json')
    app[rel(fp)]=hashlib.sha256(fp.read_bytes()).hexdigest()
    save(work/'applied.json',app)
    print('reference labels',groups,len([s for sc in board['scenes'] for s in sc['shots'] if s.get('reviewOnly')]))
def movies():
    v=read(dest/'audio_preview.json')
    url='/episode-preview?path='+rel(dest)
    boardLink=dict(label='逐镜故事板与生成参考',href='/drama?drama=ai_videos/xianjian_retake&deck=board')
    v['navigation']=[boardLink,dict(href=url,label='整集预览视频')]
    save(dest/'audio_preview.json',v)
    doc={k:deepcopy(v[k]) for k in ('eyebrow','duration','lang','items','chapters','notes')}
    path=dest/'ep01_blocking_v3.mp4'
    doc.update(video=rel(path),title='第 1 集 · 三更之约',tagline='有声故事板 v3 · 蓝 逍遥　金 婶婶　灰 道士　紫 首领　青绿 随从 · 仅供审看',sha256=sha(path),navigation=[boardLink,dict(label='逐帧有声故事板',href=url+'&audio=1')])
    for it in doc['items']:
        it['title']=it['chapter'].upper()+' · '+it['title']
        it.pop('frames')
    save(dest/'preview.json',doc)
if __name__=='__main__':
    movies()
    if '--movies' not in sys.argv:labels()
