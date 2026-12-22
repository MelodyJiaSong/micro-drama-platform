from shared import *
from playwright.sync_api import sync_playwright
import math
def sheet(images,name,w=302,cols=4):
    h=round(w*9/16)
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True)
        pg=b.new_page(viewport={'width':w*cols,'height':(h+18)*math.ceil(len(images)/cols)})
        page=work/(name+'.html')
        page.write_text('<body style="margin:0;background:#191919;color:white;font:14px Arial;display:grid;grid-template-columns:repeat('+str(cols)+',1fr)">'+''.join(f'<div style="height:{h+18}px"><img style="display:block;object-fit:contain;width:{w}px;height:{h}px" src="{(root/path).as_uri()}">{key}</div>' for key,path in images),encoding="utf8")
        pg.goto(page.as_uri(),wait_until="load")
        assert pg.evaluate("[...document.images].every(i=>i.naturalWidth>0)")
        pg.screenshot(path=str(work/(name+'.jpg')),type='jpeg',quality=86)
        b.close()
if __name__=='__main__':
    data=read(old/'frames.json' if sys.argv[1]=='old' else work/'frames.json')
    images=[(k+' '+str(i+1),f['image']) for k,fr in data.items() for i,f in enumerate(fr) if k in sys.argv[2:]]
    if sys.argv[1]=='old':
        print('durations')
        v=read(ref/'audio_preview.json')
        print(' '.join('%s=%.1f'%(frame_key(a),a['end']-a['t']) for a in v['items'] if a['end']-a['t']>4. or a['chapter'] in ('s5','s6')))
        print('cues',[(a['t'],a['text']) for a in v['cues'] if a['t']<47 or a['t']>286])
    sheet(images,sys.argv[1],268,5)
