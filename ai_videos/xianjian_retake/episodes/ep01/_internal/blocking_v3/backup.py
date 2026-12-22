from shared import *
import zipfile
paths=set(folders())
for n in range(1,7):
    d=ep/'scenes'/f's{n}'
    paths.update(t for t in d.rglob('*') if t.is_file() and ('资料包' in t.parts or t.name=='board.png'))
if not (work/'before.zip').exists():
    hashes={rel(t):sha(t) for t in paths}
    print([hashes[rel(t)][:8] for t in folders()],len(paths))
    with zipfile.ZipFile(work/'before.zip','x') as z:
        for t in paths:z.write(t,rel(t))
    save(work/'before_hashes.json',hashes)
