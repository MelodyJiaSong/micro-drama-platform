from audit import *
from playwright.sync_api import sync_playwright
reg=json.loads((drama/ar.CATALOG).read_bytes())
folder=root/'ui_verified';p=folder/'test.json'
data=json.loads(p.read_bytes());row=data['pages']['tomb/tomb']
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome',headless=True)
 a=b.new_page(viewport={'width':1460,'height':940})
 a.set_default_timeout(120000);a.goto(row['instance'],wait_until='domcontentloaded')
 link=a.get_by_text('下载实例 Blender 工程',exact=True);link.wait_for()
 print(link.evaluate('e=>e.outerHTML')[:550],flush=True)
 row['downloads']=link.count();row['target']=link.get_attribute('href')
 with a.expect_download(timeout=160000)as dl:link.click()
 d=dl.value;row['sha']=sha(d.path());row['matches']=row['sha']==reg['buildings']['tomb']['blender']['sha256']
 d.delete();print(row['matches']);dump(p,data);b.close()
