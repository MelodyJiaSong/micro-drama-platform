from common import *
import zipfile
from contract import path_for
dst=src/'sources_v1.zip'
if dst.exists():raise FileExistsError(dst)
paths=[]
for s in read(src/'prompts.json')['content']['scenes']:
    paths.extend((ep/'scenes'/s['id']/'board').rglob('*'))
    for sh in s['shots']:
        folder=path_for(sh['id'])
        paths.extend(folder.rglob('*'))
        paths.extend((folder.parent/'planning').rglob('*'))
for name in ['continuity.json','review_navigation.json']:paths.append(ASSETS/'_internal'/name)
files=sorted({f for f in paths if f.is_file()})
with zipfile.ZipFile(dst,'x',compression=zipfile.ZIP_STORED) as z:
    for f in files:z.write(f,rel(f))
with zipfile.ZipFile(dst) as z:
    assert z.testzip()==None
    print(len(files),dst.stat().st_size)
save(src/'hashes.json',{rel(f):sha(f) for f in files})
