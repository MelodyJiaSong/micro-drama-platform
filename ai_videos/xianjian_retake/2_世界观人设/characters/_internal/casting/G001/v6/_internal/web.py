from publish import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
from urllib.request import urlopen
def checkweb():
 with sync_playwright() as pw:
  br=pw.chromium.launch(channel='chrome',headless=True)
  page=br.new_page(viewport={'width':1640,'height':1140},device_scale_factor=2)
  page.set_default_timeout(24000)
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)[:200]))
  page.goto(cardurl,wait_until='domcontentloaded')
  navlink=page.get_by_text(label,exact=True)
  navlink.first.wait_for()
  print('found from c1',navlink.first.get_attribute('href'),flush=True)
  navlink.first.click()
  page.wait_for_function("()=>document.querySelectorAll('.cast-img img').length===10&&Array.from(document.querySelectorAll('.cast-img img')).every(t=>t.complete&&t.naturalWidth>=900)")
  assert unquote(gallery)==unquote(page.url),(page.url,gallery)
  assert page.locator('.cast-grid').count()==1
  shots=page.locator('.cast-img img')
  dims=[]
  for i in range(10):
   code='X'+str(i+46);candidate=shots.nth(i)
   assert rel(dest/(code+'.png')) in unquote(candidate.get_attribute('src'))
   dims.append([code,*candidate.evaluate('i=>[i.naturalWidth,i.naturalHeight]')])
  page.locator('.cast-grid').scroll_into_view_if_needed()
  page.screenshot(path=str(base/'gallery.jpg'),type='jpeg',quality=88,scale='css')
  page.locator('.cast-grid').screenshot(path=str(dest/'X46-X55.jpg'),type='jpeg',quality=96,animations='disabled')
  page.locator('.cast-img').first.click()
  page.get_by_text('加一张对照',exact=True).first.click()
  page.locator('.cast-switch select').nth(1).select_option('X55')
  page.wait_for_function("()=>[...document.querySelectorAll('.cast-duo img')].filter(t=>t.complete&&t.naturalWidth>=900).length===2")
  assert 'X55.png' in page.locator('.cast-duo img').nth(1).get_attribute('src')
  page.get_by_role('button',name='关闭大图').click()
  page.get_by_text('试片定妆',exact=True).first.click()
  assert 'c1_李逍遥.png' in unquote(page.locator('.cast-duo img').first.get_attribute('src'))
  page.get_by_role('button',name='关闭大图').click()
  page.locator('.cast-choose').last.click()
  assert page.locator('.cast-choose').last.get_attribute('aria-pressed')=='true'
  page.reload(wait_until='domcontentloaded')
  page.wait_for_function("()=>document.querySelector('.cast-grid article:last-child .cast-choose')?.getAttribute('aria-pressed')==='true'")
  assert not errors,errors
  br.close()
  print('10 portraits, pair, base, and selection OK',dims,flush=True)
  download='http://127.0.0.1:8766/api/media?'+urlencode(dict(path=rel(archive)),safe='/')
  with urlopen(download,timeout=15)as r:
   assert hashlib.sha256(r.read()).hexdigest()==sha(archive)
  sheet=download[:-3]+'jpg'
  with urlopen(sheet,timeout=15)as r:
   assert hashlib.sha256(r.read()).hexdigest()==sha(dest/'X46-X55.jpg')
  print(sheet)
  save(base/'webcheck.json',dict(url=gallery,images=dims,original=sha(outfit),archive=download,sheet=sheet,pair=['X46','X55'],errors=errors,at=datetime.datetime.now().isoformat(timespec='seconds')))
  print(gallery,download)
if __name__=='__main__':checkweb()

