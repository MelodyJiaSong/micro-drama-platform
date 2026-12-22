from shared import *
from PIL import Image
import cv2,numpy as np
def problems(frames):
    failures={}
    def check(k,label,flag):
        if not flag:failures.setdefault(k,[]).append(label)
    for f in frames:
        k=f['key'];name=Path(f['image']).stem
        actor={a[0]:a for a in f['actors']}
        if k=='4.11':
            with Image.open(root/f['image']) as im:
                check("handoff",name,ct.glaze(im)==1)
        if k=='1.2':
            check("rest",name,1 in actor and actor[1][-1]=='lie' and 'elbow' in f.get('anchors',{}))
        if k in ('1.7','1.13','5.7'):
            check('contact',name,'grip' in f.get('anchors',{}))
        if f.get('beat') in ('踏剑','失衡','站稳','穿云','俯冲','加速','入洞'):
            check('board',name,'blade' in f.get('anchors',{}))
        if k=='1.25' and f.get('beat') in ('撞壁','坠落','伸手'):
            check("cliff",name,'swordTip' in f.get('anchors',{}))
        if k=='2.1':
            check("rope",name,'rope' in f.get('anchors',{}))
    return failures
if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
        pg=b.new_page()
        print('webgl',pg.evaluate("!!document.createElement('canvas').getContext('webgl2')"))
        b.close()
    fr=readframes(ref)
    print('checks requiring measurement or fix',problems(fr))
    save(work/'before.json',problems(fr))
    for k in ('4.11','5.7','1.25','1.20','6.7','6.10'):
        a=next(x for x in read(ref/'audio_preview.json')['items'] if frame_key(x)==k)
        print(k,a['t'],a['end'],a['subtitle'])
    for f in folders():print(f.name,sha(f)[:8])
    for g in ('2.1','2.2','3.5','4.10','6.7'):
        print(g,read(path_for(keyid(g))/'manifest.json')['key'])

