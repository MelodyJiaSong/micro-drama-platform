from pathlib import Path
w=Path(__file__).resolve().parent
exec((w/'guides.py').read_text('utf-8-sig').replace('[(2,13),(4,86)]','[(2,13)]').replace('V((.65,.65,.52))','V((1.14,1.14,1.49))').replace("f'letter{key}.png'","f'clear{key}.png'"))
