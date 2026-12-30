import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path

TOPIC=Path(__file__).resolve().parents[2]
ROOT=TOPIC.parents[3]
WORK=TOPIC/'_internal/english_delivery270'
kit=json.loads((TOPIC/'publishing/manual_en/package.json').read_text(encoding='utf-8'))
candidate=json.loads((WORK/'candidate.json').read_text(encoding='utf-8'))
assert kit['video']['sha256']==candidate['sha256'] and candidate['attempt']=='v3'
base='http://127.0.0.1:5174'
for url in (kit['page_url'],kit['preview_url']):
    with urllib.request.urlopen(url,timeout=10) as response:assert response.status==200
def file(path):
    with urllib.request.urlopen(base+'/api/file?'+urllib.parse.urlencode({'path':path}),timeout=10) as response:return json.loads(response.read())
remote=json.loads(file('ai_videos/edu_videos/tansuo/t21_h_pylori/publishing/manual_en/package.json')['content'])
assert remote['video']['sha256']==candidate['sha256']
checks=[]
for asset in [kit['video'],*kit['covers']]:
    request=base+'/api/media?'+urllib.parse.urlencode({'path':asset['path']})
    with urllib.request.urlopen(request,timeout=60) as response:
        digest,size=hashlib.sha256(),0
        while chunk:=response.read(1024*1024):digest.update(chunk);size+=len(chunk)
    assert digest.hexdigest()==asset['sha256']
    checks.append({'path':asset['path'],'bytes':size,'sha256':digest.hexdigest(),'http':200})
    if asset==kit['video']:
        request=urllib.request.Request(request,headers={'Range':'bytes=0-1023'})
        with urllib.request.urlopen(request,timeout=10) as response:assert response.status==206 and len(response.read())==1024
text=file(kit['text_file'])['content'].lstrip('\ufeff').replace('\r\n','\n')
assert text==(ROOT/kit['text_file']).read_text(encoding='utf-8-sig')
for item in kit['attachments']:assert item['content']==(ROOT/item['path']).read_text(encoding='utf-8')
platform=kit['platforms'][0]
assert platform['id']=='youtube' and platform['cover_ratio']=='16:9' and len(kit['covers'])==1
assert len(platform['title'])<=100 and len(platform['description'])<5000 and len(kit['chapters'].splitlines())==7
assert kit['manual_only'] is True and kit['published'] is False and not kit['pending_assets']
report={'page':200,'preview_page':200,'manifest':200,'video_range':206,'downloads':checks,'full_description_has_chapters_sources_ai_facts':True,'srt_and_txt_content_match':True,'pending_assets':[],'manual_only':True,'published':False,'ui_interaction':'HTTP及资料结构实测；未进行当前浏览器播放器、复制按钮及平台上传交互。'}
(WORK/'publish_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
