"""Render only failed pronunciations and omitted words. No change to displayed text."""
from voice_batch import Topic,topic,LineRecords,run_manifest,json,sys,hashlib,ThreadPoolExecutor
from tools import media_audio

# A homophone or spelling can steer the voice without changing the displayed word.
fixes = {
    ('zh','l02',2):('再调一次模型','再掉一次模型','原语音把“调一次模型”读成 tiáo，需 diào。'),
    ('zh','l04',2):('它看不到。标准要是含糊，它可能','它看不到。 标准要是含糊， 它可能','原语音漏掉“标准要是含糊”，明确停顿。'),
    ('zh','l06',2):('统计行数','统计航数','原语音读近 héng shù，使用同音字引导 háng shù。'),
    ('zh','l15',2):('填 null。','填 N U L L。','原语音把 null 读近 no，逐字母念清。'),
    ('en','l17',2):('agreement while missing','agreement, while missing','The previous take dropped the clause on missing all ten failures.'),
}
original_id=media_audio.audio_request_id
def guarded_id(model,text,attempt,options,retry_of=None):
    if retry_of:raise RuntimeError('Manually reconcile the original job '+retry_of)
    return original_id(model,text,attempt,options)
def record(key):
    lang,lid,attempt=key
    t=Topic(topic,lang)
    base=t.lines_dir
    lines=LineRecords(base)
    previous=lines.get(f'{lid}_s1.json')
    master=json.loads((base/'gen.json').read_text('utf8'))
    item=next(i for i in master['items'] if i['id']==lid)
    assert previous['text']==item['text'] and previous['sha256']==hashlib.sha256((base/previous['audio']).read_bytes()).hexdigest()
    before,after,reason=fixes[key]
    assert item['text'].count(before)==1
    prompt=item['text'].replace(before,after)
    review=dict(reason=reason,original_request_id=previous['request_id'],display=item['text'],spoken=prompt,
                original_audio_sha256=previous['sha256'],source='mix_1_'+lang,review='Codex')
    spec=dict(voice=master['voice'],items=[dict(id=lid,text=prompt,seeds=[attempt])])
    folder=base/'batches'/f'pickup_{lid}_{attempt}'
    folder.mkdir(parents=True,exist_ok=True)
    for name,content in [('gen.json',spec),('review.json',review)]:
        file=folder/name
        if file.exists():assert json.loads(file.read_text('utf8'))==content
        else:file.write_text(json.dumps(content,ensure_ascii=False,indent=2),encoding='utf8')
    run_manifest(folder/'gen.json',[])

if __name__=='__main__':
    media_audio.audio_request_id=guarded_id
    targets=[(i[:2],i[2:5],int(i[5:])) for i in sys.argv[1:]]
    assert targets and len(set(targets))==len(targets)
    with ThreadPoolExecutor(max_workers=3) as jobs:list(jobs.map(record,targets))
