"""Deterministic, offline checks. This file cannot grant a review or make a generation request."""
from produce import *
from collections import Counter
from datetime import datetime,timezone
from tools.production_checklist import ProductionChecklist
import zipfile
from urllib.parse import urlsplit,parse_qs,unquote
NOW=lambda:datetime.now(timezone.utc).isoformat()
CHECK=HERE/'qa'
choices=CHAR/'_internal/casting/G001/selected/X28-S33'
joint=choices/'voiced'
selection=read(joint/'selection.json')
voices=read(HERE/'qa/alignment.json')
preview=read(P/'audio_preview.json')
def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
def decode(path):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
def actor_proof():
    log=(CHAR/'_internal/request_log.md').read_text('utf8').replace(chr(92),'')
    by_seconds={}
    for r in log.split('## '):
        if '"credit_count":' not in r or '"duration":' not in r:continue
        seconds=int(re.findall('"duration": *(\\d+)',r)[-1])
        by_seconds[seconds]={'submit_id':re.findall('"submit_id": *"([^"]+)"',r)[-1],
                            'reported_credits':int(re.findall('"credit_count": *(\\d+)',r)[-1])}
    actors={}
    for key,variant in ACT.items():
        base=CHAR/key
        folder=base/variant
        prefix,code=variant.split('_')
        obj=next(c for c in selection['actors'] if c['code']==code)
        clip=folder/(variant+'_turntable.mp4')
        raw=folder/'_internal/turn'
        ff=probe(clip);duration=float(ff['format']['duration'])
        spec=read(raw/'frames.json')
        voice=read(raw/'asr.json')
        assert sha(clip)==spec['sha256']==sha(base/(key+'_turntable.mp4'))
        assert sha(folder/(variant+'.png'))==sha(base/(key+'.png'))
        assert (REPO/obj['output']).samefile(clip)
        track=next(s for s in ff['streams'] if s['codec_type']=='video')
        assert track['width']==720 and track['height']==1280 and track['codec_name']=='h264'
        assert any(s['codec_name']=='aac' for s in ff['streams']) and abs(obj['seconds']-duration)<.1
        assert voice['http_status']==200
        clean=lambda line:re.sub('[^一-鿿]','',line)
        assert clean(obj['line']['text'])==clean(voice['actual_transcription']['text']),(code,voice['actual_transcription']['text'])
        decode(clip)
        for file in spec['sheet']['sources']:
            assert sha(base/'views'/(key+'_'+file['role']+'.png'))==file['sha256']
        sheet=folder/(prefix+'_views.png')
        assert sha(sheet)==sha(base/'views'/(key+'_views.png'))
        assert sha(folder/(prefix+'_audio.mp3'))==sha(base/'views'/(key+'_audio.mp3'))
        actors[code]=dict(clip=rel(clip),duration=duration,seconds=obj['seconds'],sha256=sha(clip),sheet=rel(sheet),sheet_sha256=sha(sheet),frame_evidence=rel(raw/'frames.json'),
                        rear=spec['back_source'],dialogue=voice['actual_transcription']['text'],**by_seconds[obj['seconds']])
    print('Actors',[(k,x['duration'],x['reported_credits'],x['rear']) for k,x in actors.items()])
    assert len(set(v['submit_id'] for v in actors.values()))==2
    return actors
def sources():
    items={};by_game={}
    for g,count in [('G001',74),('G002',101)]:
        d=CAP/g;reg=read(d/'register.json')
        local=[]
        for r in reg['receipts']:
            batch=d/r['batch']
            m=read(batch/'manifest.json')
            assert m['scene']==g
            assert len(r['hashes'])==len(m['items'])
            for it in m['items']:
                p=batch/it['file']
                fp=sha(p)
                assert fp==r['hashes'][it['file']],p
                items[g,r['batch']+'/'+it['id']]=(it['category'],it.get('at_ms'),fp)
                local.append(it['category'])
        assert len(local)==count
        by_game[g]=dict(count=len(local),categories=dict(Counter(local)),batches=len(reg['receipts']),feedback_count=len(reg['feedback']),hashes_checked=True)
        nav=read(d/'continuity.json')['adaptation']
        assert nav['preview']==P.name and nav['scene']==('s1' if g=='G001' else 's2')
    for s in read(EP/'_internal/source_map.json')['shots']:
        for r in s['references']:
            query=parse_qs(urlsplit(r['href']).query)
            cat,ms,fp=items[query['scene'][0],query['item'][0]]
            assert ms==r['ms'] and cat==query['category'][0] and query['item']==[r['id']]
    print('Game',len(items))
    return by_game
def edition():
    pages=read(EP/'storyboard/storyboard.json')['scenes']
    film=read(EP/'filming.json');story=read(EP/'story.json')
    assert not story['approved_revision'] and not film['approved_revision']
    assert film['source_revision']==digest({'content':story['content'],'source_revision':story['source_revision']})
    cues=preview['cues']
    assert all(x['t']<x['end'] and x['end']<=y['t']+.001 for x,y in zip(cues,cues[1:]))
    assert [c['t'] for c in preview['chapters']]==[0,85]
    assert len(preview['items'])==44 and len(cues)==63
    receipts=[]
    for sc,fg in zip(pages,film['content']['scenes'],strict=True):
        board=read(EP/'scenes'/sc['id']/'board/scene_board.json')
        assert len(sc['shots'])==22 and len(board['panels'])==22
        for card,shot,panel in zip(sc['shots'],fg['shots'],board['panels'],strict=True):
            s=S[len(receipts)];item=preview['items'][len(receipts)]
            assert s['scene']==sc['id']==fg['id']==board['scene']==item['chapter']
            assert card['id']==s['id']==panel['shot']==shot['id']
            assert card['image']['path']==rel(primary(s))==panel['board']==item['frames'][0]['original']
            assert abs(card['duration']-(item['end']-item['t']))<=.01
            assert card['handleDuration']==shot['duration']==panel['end']-panel['start']
            assert all((REPO/x['original']).is_file() and (REPO/x['image']).is_file() for x in item['frames'])
            if s['take']:
                m=read(V/'_internal'/(s['take']+'.json'))
                assert sha(REPO/s['wav'])==m['sha256'] and s['line']==m['text']==card['dialogue'][0]['text']
                if m.get('direct'):assert sha(REPO/m['source'])==m['source_hash']
            receipts.append(s['id'])
    assert len(receipts)==44
    assert sum(len(i['frames']) for i in preview['items'])==61
    assert len(set(f['original'] for i in preview['items'] for f in i['frames']))==60
    assert len(set(sha(REPO/f['original']) for i in preview['items'] for f in i['frames']))==60
    assert len(voices['lines'])==32 and voices['human_approval']==False
    for t in preview['audioTracks']+[{'path':rel(V/'preview.m4a')}]:
        path=REPO/t['path']
        meta=probe(path)
        assert abs(float(meta['format']['duration'])-(doc['duration'] if path.parent==P else 235.1))<.06
        decode(path)
    audio_proof=Counter(s['voice_from'] for s in S if 'voice_from' in s)
    assert sorted(audio_proof.values())==[2,3,27]
    packed=read(CHECK/'packages.json')
    for obj in packed:
        assert sha(REPO/obj['path'])==obj['sha256']
    http=read(A/'http-check.json')
    assert all(sha(REPO/k)==h for k,h in http)
    played=read(A/'full-playthrough.json')
    assert len(played['frames'])==61 and len(played['cues'])==63 and len(played['shots'])==44
    assert not played['errors'] and not any(t[1] in ('waiting','stalled','error') for t in played['events'])
    assert [x[1] for x in played['frames']]==[Path(f['image']).name for it in preview['items'] for f in it['frames']]
    assert [x[1] for x in played['cues']]==[c['text'] for c in cues]
    print('Edition',len(receipts),'shots. Audio:',audio_proof,'clocks',doc['duration'],read(V/'timeline.json')['total'])
    return dict(shot_count=44,cues=63,stills=60,exposures=61,voice_sources=dict(audio_proof),http_links=len(http),archived=len(snapshot()),
                sources_checked=True,chromium=dict(tested_full_playback=True,errors=played['errors'],events=played['events'],voice_review=False))
def run():
    report=dict(actors=actor_proof(),game=sources(),trial=edition(),time=NOW(),independent_review='pending',human_listening='pending',generated_film=False)
    save(CHECK/'verification.json',report)
if __name__=='__main__':run()
