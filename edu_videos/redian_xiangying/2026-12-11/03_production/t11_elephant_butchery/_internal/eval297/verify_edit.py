from cut import *
sys.path.insert(0,str(R/"tools"))
import re
from edu_video import trimmed, SR
tl=read(D/'audio/preview/v2/timeline.json')
takes=read(D/'audio/preview/v2/lines/takes.json')
script=dict(re.findall(r'^- (l\d+): (.+)$',(D/'script.md').read_text(encoding='utf8'),re.M))
captions=read(O/'captions.s1.zh.json')['cues']
shots=read(O/'timeline.json')['shots']
groups=read(W/'review/coverage.json')['groups']
layers=read(W/'layers.json')
assert len(script)==len(shots)==len(tl['shots'])==13
records=[]
for i,(s,t) in enumerate(zip(shots,tl['shots'])):
    voice=t['lines'][0]
    lid=s['line_id']
    assert voice['text']==script[lid] and s['shot']==t['id'] and s['t']==t['start'] and s['end']==t['start']+t['duration']
    assert 0<=voice['start']<voice['end']<=t['duration']
    src=next(R/v['wav'] for v in takes.values() if v['text']==script[lid])
    seconds=len(trimmed(src))/SR
    assert abs(seconds-(voice['end']-voice['start']))<.05,(lid,seconds,voice)
    records.append(dict(line=lid,wav=src.relative_to(R).as_posix(),sha256=sha(src),seconds=seconds))
    if i>=7: continue
    cc=[b for b in captions if b['shot']==s['shot']]
    assert ''.join(b['text'] for b in cc).replace(chr(10),'')==script[lid],(cc,script[lid])
    assert all(s['t']<=b['t']<b['end']<=s['end'] for b in cc)
    assert min(g['start'] for g in groups if g['shot']==s['shot'])==24*s['t']
    assert max(g['end'] for g in groups if g['shot']==s['shot'])==24*s['end']
    for block in [u for u in layers if u['shot']==s['shot']]:
        assert [a for a in block['layers'] if a.get('operation')=='image']==s['source_image_operations']
def packets(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_packets','-show_data_hash','sha256','-show_entries','packet=data_hash,pts_time','-of','json',str(p)]))['packets']
audio=D/'audio/preview/v2/ep01.m4a'
new=packets(OUT)
assert new==packets(O/OUT.name)==packets(audio)[:len(new)]
assert float(new[-1]['pts_time'])>shots[6]['speech_actual_end']
photo=next(o for o in layers[0]['layers'] if o.get('operation')=='image')
x,y,w,h=photo['placement_px']
save(W/'edit_check.json',dict(video=sha(OUT),voice_sources=records,packets=len(new),audio_v2=sha(audio),caption_blocks=len(captions),shots=7,first_image_rect=photo['placement_px'],area=w*h/(1080*1920),note='矩形面积未扣叠字、箭头和估重条，仅供对照，不是可见面积或审美分。所有照片裁切与落位均与上版相同。逐句文件、文本、时长及音轨包一致性，未另做转写或听感评价。'))
print('OK',len(records),len(new),len(captions),w*h/(1080*1920))

