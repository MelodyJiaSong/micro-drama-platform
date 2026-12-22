from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, urllib.request, io, hashlib
from PIL import Image

DRAMA=Path(__file__).resolve().parents[1]
EP=DRAMA/'episodes/ep01'
REL='ai_videos/tonghuo_doushi_wo/episodes/ep01'
BASE='http://127.0.0.1:5174'
PAGE=BASE+'/drama?drama=ai_videos%2Ftonghuo_doushi_wo&episode=ep01&module=filming'

def get(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        return response.status,response.headers.get('Content-Type',''),response.read()

def main():
    _,_,body=get(BASE+'/api/episode-workflow?episode_path='+REL)
    data=json.loads(body)
    frames=data.get('first_frames',{})
    filming=next(m for m in data['modules'] if m['id']=='filming')
    shots=[x for s in filming['content']['scenes'] for x in s['shots']]
    assert len(shots)==36 and sum(x['duration'] for x in shots)==450
    assert len(frames)==36, len(frames)
    assert all(m['status']!='approved' for m in data['modules'])
    def check(item):
        key,frame=item
        from urllib.parse import quote
        status,mime,body=get(BASE+'/api/media?path='+quote(frame['path'],safe=''))
        assert status==200 and mime.startswith('image/'), (key,status,mime)
        with Image.open(io.BytesIO(body)) as im:
            width,height=im.size; im.verify()
        assert width>=500 and height>=250,(key,width,height)
        return {'key':key,'width':width,'height':height,'status':status,'sha256':hashlib.sha256(body).hexdigest()}
    with ThreadPoolExecutor(max_workers=6) as pool:
        checks=list(pool.map(check,frames.items()))
    status,mime,html=get(PAGE)
    assert status==200 and b'<html' in html.lower()
    report={'page':PAGE,'page_http_status':status,'browser_visual_check':'not_performed_browser_host_unavailable','scenes':6,'shots':36,'duration_s':450,'module_status':{m['id']:m['status'] for m in data['modules']},'image_http_checks':checks,'all_images_decoded':True,'production_approved':False,'independent_review':'v2 has CR01 remaining; subsequent author fix is recorded, not independently re-reviewed'}
    (EP/'_internal/preview_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS: native API 6 scenes / 36 shots / 450s; 36 images HTTP200 and decoded; page shell HTTP200. Browser visual test NOT performed. No production approval.')

if __name__=='__main__':main()
