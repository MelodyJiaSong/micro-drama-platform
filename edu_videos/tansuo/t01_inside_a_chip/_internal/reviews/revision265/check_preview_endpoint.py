"""Check the served candidate and range decoding; this is not a browser test."""
from pathlib import Path
import hashlib
import json
import subprocess
from urllib.parse import quote
import requests

ROOT=Path(__file__).resolve().parents[6]
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
relative='edu_videos/tansuo/t01_inside_a_chip/previews/review265_zh'
base='http://127.0.0.1:5174'
page=base+'/episode-preview?path='+quote(relative,safe='')
manifest=json.loads((ROOT/relative/'preview.json').read_text(encoding='utf8'))
response=requests.get(page,timeout=30)
assert response.status_code==200
api=requests.get(base+'/api/file',params={'path':relative+'/preview.json'},timeout=30)
api.raise_for_status()
served=json.loads(api.json()['content'])
assert served==manifest
video=ROOT/manifest['video']
assert hashlib.sha256(video.read_bytes()).hexdigest()==manifest['video_sha256']
url=base+'/api/media?path='+quote(manifest['video'],safe='')+'&v=265'
partial=requests.get(url,headers={'Range':'bytes=0-4095'},timeout=30)
assert partial.status_code==206
assert partial.headers['Content-Type'].startswith('video/mp4')
assert partial.content==video.read_bytes()[:4096]
samples=[]
for t in [.15,manifest['duration']/2,manifest['duration']-.25]:
    def frame_md5(source):
        return subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(source),
            '-frames:v','1','-f','md5','-'],timeout=90).decode().strip()
    remote=frame_md5(url);local=frame_md5(video)
    assert remote==local
    samples.append({'t':t,'served_frame_equals_local':True,'frame_md5':remote})
items=manifest['items'];chapters=manifest['chapters']
assert len(items)==28 and len(chapters)==8
assert all(abs(a['end']-b['t'])<.002 for a,b in zip(items,items[1:]))
counts={};labels=[]
for item in items:
    assert item['chapter'] in {c['id'] for c in chapters}
    scene=item['chapter'];counts[scene]=counts.get(scene,0)+1
    labels.append({'shot':item['title'].split(' · ')[0],'scene':scene,'st':counts[scene],
        't':item['t'],'end':item['end']})
report={'page':page,'video_sha256':manifest['video_sha256'],'page_http':response.status_code,
    'api_manifest_equals_local':True,'range_status':partial.status_code,
    'content_range':partial.headers.get('Content-Range'),'network_decode_samples':samples,
    'scene_shot_mapping':labels,'mapping_source':'EpisodeFilmPreview uses these items/chapters; existing component/function tests passed.',
    'browser_playback':'not_tested: isolated browser access host unavailable',
    'scope':'HTTP identity, byte ranges, network decode and data mapping only; no browser interaction claim.'}
(P/'_internal/reviews/revision265/endpoint_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'page':page,'http':200,'range':206,'network_decode_samples':len(samples),'browser':'unavailable'},ensure_ascii=False))
