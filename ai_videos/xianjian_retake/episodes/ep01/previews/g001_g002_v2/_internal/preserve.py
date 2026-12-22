"""Retain the entire previous pilot before switching any canonical images, shots, text or audio entry."""
from pathlib import Path
import shutil,hashlib,json
HERE=Path(__file__).resolve().parent
EP=HERE.parents[2];D=EP.parents[1];V1=EP/'previews/g001_v1';ARCHIVE=V1/'_internal/previous_sources'
REPO=next(x for x in HERE.parents if (x/'tools/audio_preview.py').is_file())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda p:json.loads(p.read_text('utf8'))
def rel(p):return p.relative_to(REPO).as_posix()
def save(p,data):
    p.parent.mkdir(exist_ok=True,parents=True)
    b=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf8')
    if p.exists() and b==p.read_bytes():return
    tmp=p.with_name(p.name+'.part');tmp.write_bytes(b);tmp.replace(p)
def old(p):return ARCHIVE/p.relative_to(D)
def snapshot():
    metadata=ARCHIVE/'snapshot.json'
    if metadata.exists():
        frozen=read(metadata)
        for name,d in frozen.items():assert sha(old(REPO/name))==d,name
        return frozen
    for f in ['story','filming']:
        assert not read(EP/(f+'.json')).get('approved_revision')
    checks=read(D/'production_checklist.json')
    assert all(s['status']=='pending' for s in checks['items'].values())
    assert len(read(EP/'storyboard/storyboard.json')['scenes'])==1
    files={EP/f for f in ('story.json','filming.json','audio_preview.json','README.md','木头剑.md','storyboard/storyboard.json','_internal/source_map.json','scenes/s1/decisions.md')}
    files.update({D/f for f in ('README.md','production_checklist.json','production_checklist.md','0_research/game_capture/_internal/G001/continuity.json','0_research/game_capture/README.md','0_research/game_capture/采集提示词.md')})
    files.add(V1/'audio_preview.json')
    for f in ('shots','board'):
        files.update(p for p in (EP/'scenes/s1'/f).rglob('*') if p.is_file())
    for key in ('c1_李逍遥','c2_李大娘'):
        base=D/'2_世界观人设/characters'/key
        files.update(p for p in base.iterdir() if p.is_file())
        files.update(p for p in (base/'views').iterdir() if p.is_file())
    frozen={}
    for p in sorted(files):
        assert p.is_file() and p.is_relative_to(D) and not p.is_symlink(),p
        dest=old(p);dest.parent.mkdir(exist_ok=True,parents=True)
        if not dest.exists():shutil.copy2(p,dest)
        assert sha(p)==sha(dest)
        frozen[rel(p)]=sha(p)
    save(metadata,frozen)
    return frozen
def ensure_file(target, replacement, frozen):
    # An unknown edit is never a valid version to replace.
    if target.exists():
        current=sha(target)
        if current==sha(replacement):return
        assert current==frozen.get(rel(target)),target
    target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_name(target.name+'.new')
    shutil.copy2(replacement,temp)
    assert sha(temp)==sha(replacement)
    temp.replace(target)
if __name__=='__main__':print('Frozen & byte checked',len(snapshot()))
