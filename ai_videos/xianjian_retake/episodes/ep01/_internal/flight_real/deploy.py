from pathlib import Path
import shutil
w=Path(__file__).parent
b=w/'_internal/ui_build';d=Path('projects/ai_video_management/apps/api/static')
assert 'index-C1-vLl-I.js' in (d/'index.html').read_text('utf8') or (b/'index.html').read_bytes()==(d/'index.html').read_bytes()
for f in (b/'assets').iterdir():
 if f.is_file() and (not (d/'assets'/f.name).exists() or f.read_bytes()!=(d/'assets'/f.name).read_bytes()):
  shutil.copy2(f,d/'assets'/f.name)
shutil.copy2(b/'index.html',d/'motion-update.tmp')
(d/'motion-update.tmp').replace(d/'index.html')
print('deployed')


