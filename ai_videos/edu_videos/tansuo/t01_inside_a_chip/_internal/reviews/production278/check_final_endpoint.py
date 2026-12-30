"""Verify served whole-cut identity/ranges/decoding, without claiming browser clicks."""
import hashlib,json,subprocess,sys
from pathlib import Path
from urllib.parse import quote
import requests
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278';read=lambda p:json.loads(p.read_text(encoding='utf8'))
relative='edu_videos/tansuo/t01_inside_a_chip/previews/native278_v2_zh';manifest=read(ROOT/relative/'preview.json');base='http://127.0.0.1:5174';page=base+'/episode-preview?path='+quote(relative,safe='')
response=requests.get(page,timeout=20);assert response.status_code==200
served=requests.get(base+'/api/file',params={'path':relative+'/preview.json'},timeout=20);served.raise_for_status();assert json.loads(served.json()['content'])==manifest
video=ROOT/manifest['video'];assert hashlib.sha256(video.read_bytes()).hexdigest()==manifest['video_sha256'];media=base+'/api/media?path='+quote(manifest['video'],safe='')+'&v=2782'
partial=requests.get(media,headers={'Range':'bytes=0-4095'},timeout=20);assert partial.status_code==206 and partial.content==video.read_bytes()[:4096] and partial.headers['Content-Type'].startswith('video/mp4')
report_path=R/'endpoint_verification_v2.json';metadata_only='--metadata-only'in sys.argv
if metadata_only:
    previous=read(report_path);assert previous['video_sha256']==manifest['video_sha256'];samples=previous['network_decode_samples']
else:
    samples=[];times=[.15,manifest['duration']/2,manifest['duration']-.25]+[c['t']+.05 for c in manifest['chapters'][1:]]
    for t in times:
        def md5(source):return subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(source),'-map','0:v:0','-an','-frames:v','1','-pix_fmt','rgb24','-f','md5','-'],timeout=90).decode().strip()
        remote=md5(media);local=md5(video);assert remote==local;samples.append({'t':t,'network_frame_equals_local':True,'frame_md5':remote})
items=manifest['items'];chapters=manifest['chapters'];assert len(items)==27 and len(chapters)==8;assert all(abs(a['end']-b['t'])<.002 for a,b in zip(items,items[1:]))
counts={};mapping=[]
for item in items:
    assert item['chapter']in{c['id']for c in chapters};scene=item['chapter'];counts[scene]=counts.get(scene,0)+1;mapping.append({'id':item['title'].split(' · ')[0],'scene':scene,'st':counts[scene],'start':item['t'],'end':item['end']})
if metadata_only:served_sha=previous['served_full_video_sha256']
else:
    digest=hashlib.sha256()
    with requests.get(media,stream=True,timeout=45)as stream:
        stream.raise_for_status()
        for chunk in stream.iter_content(1024*1024):digest.update(chunk)
    served_sha=digest.hexdigest();assert served_sha==manifest['video_sha256']
report={'page':page,'preview_metadata_sha256':hashlib.sha256((ROOT/relative/'preview.json').read_bytes()).hexdigest(),'video':manifest['video'],'video_sha256':manifest['video_sha256'],'served_full_video_sha256':served_sha,'duration':manifest['duration'],'page_http':200,'api_manifest_equals_local':True,'range_http':206,'content_range':partial.headers.get('Content-Range'),'network_decode_samples':samples,'scene_shot_mapping':mapping,'browser_interaction':'not_tested: no CUA after user Escape; no playback/click/highlight claim','scope':'Served whole-cut identity, byte ranges, network decoding at start/mid/end/all scene starts, and actual timeline data mapping only.'}
report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'page':page,'duration':manifest['duration'],'network_samples':len(samples),'page_http':200,'range_http':206},ensure_ascii=False))
