from publish import read,save,sha,work,navfile,parts,re,Path
changes=[]
for item in read(navfile)['scenePreviews']:
    if item['id'] not in parts:continue
    path=Path(item['path'])/'audio_preview.json'
    data=read(path)
    chapter,=data['chapters']
    before=chapter['title']
    after=re.sub(r'^第\s*\d+\s*集',f"第{parts[item['id']]}集",before)
    if before==after:continue
    record=dict(path=path.as_posix(),before=before,after=after,original=sha(path))
    raw=path.read_bytes()
    assert raw.count(before.encode())==1
    path.write_bytes(raw.replace(before.encode(),after.encode()))
    chapter['title']=after
    assert read(path)==data
    changes.append(dict(record,current=sha(path)))
if changes:save(work/'scene_labels.json',changes)
print(len(changes))
