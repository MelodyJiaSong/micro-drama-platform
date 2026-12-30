from pathlib import Path
z=Path(__file__).resolve().parent
code=(z.parents[1]/'ep04_s44_block10/_internal/publish.py').read_text('utf8').split("scene=Scene(")[0]
code=code.replace("id='blocking10',title='走位预演 10'","id='real11',title='拟用输入 11'").replace("sheet['variants']=[v]","v['backgrounds']=[dict(image=m['refs'][0]['path'],name='前殿 · '+i['id'],shots=[i['id']]) for i,m in zip(shots,materials)]\nsheet['variants']=[v]")
(z/'publish.py').write_text(code,'utf8')

