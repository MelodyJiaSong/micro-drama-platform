from pathlib import Path
w=Path(__file__).parent
for name in ('edit.py','display.py','cut.jpg','cutproof.json','ep1-trial.mp4'):
 p=w/name
 if p.exists()and not (w/('first-'+name)).exists():p.rename(w/('first-'+name))
s=(w/'first-edit.py').read_text('utf-8-sig').replace("(7178,7226,'B15',96)]","(7178,7226,'B15',96),(7226,7285,'B16',27)]").replace("(7178,7226)]","(7178,7226),(7226,7285)]")
s=s.replace('  raw=sp.check_output','  crop="crop=1088:612:120:0,scale=1280:720:flags=lanczos," if k=="B16" else ""\n  raw=sp.check_output').replace("f'fps=24,trim","f'{crop}fps=24,trim")
(w/'edit.py').write_text(s,'utf8')
s=(w/'first-display.py').read_text('utf-8-sig').replace("接稳后抬壶饮酒。']","接稳后抬壶饮酒。','酒剑仙一饮而尽，逍遥想拦已晚。']")
(w/'display.py').write_text(s,'utf8')
