from cast_proof import *
from urllib.request import urlopen
label='X48 与第一场'
def add():
    c=read(cc);prev=sha(cc)
    target=get(c,'c1')
    study=target['studies'];copyto=out/'prior_studies.json'
    if not copyto.exists():save(copyto,study)
    entries=[dict(label=t,path=rel(out/(n+'.png')))for f,n,t,*rest in rows]
    study['note']='第一行从左到右为 X48 原照、B 版选角近照、另做的中性正脸。第一场用中性正脸和 B 版三视图作人物参考。第二行取自本场试剪，按表情与上方对照。图中只放大了原画，梦醒中景放大后偏糊。下方转身试镜是改眼神之前的版本。'
    study['groups']=[dict(label=label,pictures=entries)]+[g for g in study['groups']if g['label']!=label]
    guardrails=read(reg)
    for i in entries+[{'path':rel(out/f)}for f in ('X48-S1.png','three.png','inn-smile.png')]:
        h=sha(root/i['path']);assert h not in guardrails['allowed']
        guardrails['review'][h]=i['path']
    assert sha(cc)==prev and target['images']==card['images']
    save(reg,guardrails)
    compact(cc,c)
def check():
    url='http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c1'
    with sync_playwright()as pw:
        b=pw.chromium.launch(channel='chrome')
        pg=b.new_page(viewport={'width':1630,'height':1040})
        pg.goto(url,wait_until='domcontentloaded')
        pg.wait_for_function('()=>{let imgs=[...document.querySelectorAll(".pc-study-grid img")];return imgs.length==6&&imgs.every(i=>i.naturalWidth>0)}',timeout=14000)
        print(pg.locator('.pc-study-grid').inner_text())
        assert pg.get_by_role('button',name=label,exact=True).first.get_attribute('aria-pressed')=='true'
        pg.locator('.pc-study-grid').screenshot(path=str(out/'in_app.png'))
        b.close()
    for f in [chosen,look,neutral,out/'X48-S1.png']:
        resp=urlopen(media(f));raw=resp.read()
        assert raw==f.read_bytes()
        print(f.name,len(raw))
if __name__=='__main__':add();check()
