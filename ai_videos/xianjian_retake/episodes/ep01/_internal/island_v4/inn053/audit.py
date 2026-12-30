from base53 import *
from playwright.sync_api import sync_playwright
def audit():
 for n in ['cutproof.json','cut.jpg','cut-plan.json','ep1-trial.mp4']:
  f=W/n
  if n in ['cutproof.json','cut.jpg']:f=W/('second-'+n)
  assert sha(f)in (ad.parent/'trialviewer/output.md').read_text('utf-8-sig')
 for n in ['cutproof.json','cut.jpg','selected-plan.json','ep1-selected.mp4']:
  assert sha(W/n)in (ad.parent/'trialviewer/final.md').read_text('utf-8-sig')
 viewer=ad.parent/'trialviewer'
 (viewer/'prompt.md').write_text('独立观众审查素材初现、回头、交壶饮酒的画面连续性。初版结论保留，初版截图和核验文件现存 second-cut.jpg、second-cutproof.json。复审要求检查三个保留切点和交壶还原。','utf8')
 event(T/'events.jsonl',event='worker.completed',worker_id='trialviewer',first=sha(viewer/'output.md'),final=sha(viewer/'final.md'))
 print('review checksums OK')
if __name__=='__main__':audit()
