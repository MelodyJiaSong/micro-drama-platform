from base import *
from playwright.sync_api import sync_playwright
import zipfile
for v in reg['environments'].values():
 c=v['comparison']
 bp=assets[c['blenderProject']['id']]
 mf=Path(assets[c['unityProject']['id']]['path'])
 m=read(mf)
 z=mf.with_name('unity.zip')
 assert sha(Path(bp['path']))==bp['sha256'] and sha(z)==m['archive']
 assert (Path('C:/workspace/XianjianEnvironmentLab')/m['scene']).is_file()
 with zipfile.ZipFile(z) as f: assert m['scene'] in f.namelist()
print(len(reg['environments']))
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome');p=b.new_page();p.goto('http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=palace',wait_until='domcontentloaded');p.locator('.er-projects a').first.wait_for(timeout=30000)
 for a in p.locator('.er-projects a').all():
  with p.expect_download() as dl:a.click()
  f=dl.value.path();print(dl.value.suggested_filename,sha(f));assert sha(f) in a.get_attribute('href')
 b.close()
