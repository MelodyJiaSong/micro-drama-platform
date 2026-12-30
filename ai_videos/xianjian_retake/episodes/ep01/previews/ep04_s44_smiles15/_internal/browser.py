from playwright.sync_api import sync_playwright
from pathlib import Path
import json
z=Path(__file__).resolve().parent
url='http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake/ep01/s44'
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome')
 p=br.new_page(viewport={'width':1510,'height':930})
 p.set_default_timeout(12000);downloads=[];p.on("download",lambda d:downloads.append(d))
 p.goto(url)
 p.locator('.seed-checks').wait_for()
 print(p.locator('.seed-checks').inner_text(),flush=True)
 assert p.locator('.seed-checks [data-status="passed"]').count()==2
 for category in ('heading','speech','ref','time'):
  assert p.locator('.seed-page mark.seed-'+category).count()>0
 p.screenshot(path=str(z/'highlights.jpg'))
 dialog=p.get_by_role('dialog')
 p.locator('.seed-open img').first.click()
 dialog.wait_for()
 assert dialog.bounding_box()['width']>1300
 p.keyboard.press('ArrowRight')
 assert '@图片2' in dialog.inner_text()
 p.keyboard.press('Escape');dialog.wait_for(state='hidden')
 p.locator('.seed-file-actions button').first.click();dialog.wait_for()
 dialog.get_by_role('button',name='关闭预览').click()
 p.locator('.seed-open').filter(has=p.locator('audio')).first.click()
 p.wait_for_function('()=>document.querySelector("dialog audio")?.duration>0')
 p.keyboard.press('Escape')
 assert len(p.context.pages)==1 and not downloads
 print("image, file name, audio, escape, arrows OK",flush=True)
 # Isolated video fixture uses existing local rehearsal only in this test page.
 def fixture(route):
  res=route.fetch();data=res.json()
  src=json.loads((z.parents[1]/'ep04_s44_faces14/preview.json').read_bytes())
  data['shots'][0]['inputs']=[dict(kind='video',role='Test',tag='@视频1',name='test.mp4',path=src['video'],sha256=src['sha256'])]
  route.fulfill(response=res,json=data)
 p.route('**/api/seedance-inputs?scene=*',fixture)
 p.reload()
 p.locator('#seed-0 .seed-open').first.click()
 p.wait_for_function('()=>document.querySelector("dialog video")?.duration>0')
 assert not downloads
 print('video fixture',dialog.locator('video').evaluate('v=>v.duration'))
 br.close()
