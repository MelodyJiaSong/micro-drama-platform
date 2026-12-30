from pathlib import Path
w=Path(__file__).parent
s=(w/'select.py.bak').read_text('utf-8-sig')
s='from pathlib import Path\nw=Path(__file__).parent\n'+s[s.index("s=(w/'second-edit.py')"):]
s=s.replace("(w/'edit.py').write_text(s,'utf8')","(w/'edit.py').write_text(s.replace('ep1-trial.mp4','ep1-selected.mp4').replace('cut-plan.json','selected-plan.json'),'utf8')")
exec(s)
