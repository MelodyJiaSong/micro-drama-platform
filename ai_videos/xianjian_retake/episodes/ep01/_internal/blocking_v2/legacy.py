from common import *
from zipfile import ZipFile
import tempfile
dest=root/'ai_videos/_internal/eval_cases'
suite=root/'specs/development/ai_video_management/_internal/eval_suite/cases'
edu=root/'edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_cases'
for slug,num in [('st17_v1',17),('st2_v2',2),('st13_v1',13),('no_material_labels_v1',0),('elephant_visual_v1',0)]:
    old=(ep/'_internal/eval_cases' if num else edu)/slug
    folder=dest/slug
    if (folder/'fixture.zip').exists():continue
    shutil.copytree(old,folder,dirs_exist_ok=True)
    if (suite/slug).is_dir():
        shutil.copytree(suite/slug,folder/'definition',ignore=shutil.ignore_patterns('*.py','__pycache__'),dirs_exist_ok=True)
    if num:
        doc=read(folder/'case.json')
        doc['frame']=str(Path(doc['frame']).name)
        doc['source']=doc['frame']
        if 'context' in doc:doc['context']=Path(doc['context']).name
        if 'source_sha256' in doc:
            f=ep/'previews/s1_cut_v3/mutoujian.mp4'
            assert sha(f)==doc['source_sha256']
            doc['source']='source.mp4'
            shutil.copyfile(f,folder/'source.mp4')
        shot=NEXT/f'_internal/boards/s1_st{num}_01.png'
        shutil.copyfile(shot,folder/'review.png')
        doc['review']='review.png'
        rubric=read(folder/'definition/rubric.json')
        rubric['frame']=doc['frame']
        save(folder/'definition/rubric.json',rubric)
        save(folder/'case.json',doc)
    if slug=='no_material_labels_v1':
        doc=read(folder/'case.json');doc.update(fixture_root='.',source_preview='preview.json')
        save(folder/'case.json',doc)
    # Freeze all legacy evidence as files, retaining the original review standards.
    files=[p for p in sorted(folder.rglob('*')) if p.is_file() and p.name not in ['fixture.zip','files.json']]
    save(folder/'files.json',{p.relative_to(folder).as_posix():sha(p) for p in files})
    with ZipFile(folder/'fixture.zip','x') as z:
        for f in files+[folder/'files.json']:z.write(f,f.relative_to(folder).as_posix())
    with tempfile.TemporaryDirectory(prefix='evidence-') as t:
        with ZipFile(folder/'fixture.zip') as z:z.extractall(t)
        for f,digest in read(Path(t)/'files.json').items():assert sha(Path(t)/f)==digest
    print(slug,len(files))

