from pathlib import Path
p=Path(__file__).parent
s=(p/'webstage.py').read_text('utf-8-sig').replace("  assert 'Unity'",'''  assert "8/8" in s.inner_text()
  print(s.locator('.asset-check').inner_text()[:40],flush=True)
  assert 'Unity' ''').replace(" p.goto('http://127.0.0.1:8766/seedance",""" assert p.locator('.er-catalog a').count()==101
 p.locator('input[aria-label="筛选环境"]').fill('shuiyue_after')
 assert p.locator('.er-catalog a').count()>0
 p.goto('http://127.0.0.1:8766/seedance""")
exec(s)
