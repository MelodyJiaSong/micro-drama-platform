"""把已核看的第一尊实景外观锁到本次独立副本的 CAM.023，核对原走位不变。"""
import hashlib
import json
from pathlib import Path
import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
episode = here.parents[2]
dest = episode / 'previews/ep03_lotus_st22_133/full.blend'
dest.parent.mkdir(parents=True, exist_ok=True)
art = episode.parents[1] / '2_世界观人设/background/xianling/lotus_court/_internal/s34_st22_133/cam023_v1.png'
parent = episode / 'previews/ep03_lotus_lab129/full.blend'
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
assert Path(bpy.data.filepath).resolve() == parent and sha(parent) == 'e143b659b129d9927ac43849bc0e3c1a84b61ca2f690184a65a4835b2d752dc7'
assert not dest.exists()
assert sha(art) == 'c54a11bd88604c70070c76d68812979efc8e3e358a35b591f2da1a30433b1f48'
log = here.parent / 'lotus_lab129/continuity.json'
rows = json.loads(log.read_bytes())
track = json.loads((here.parent / 'lotus_pass125/track.json').read_bytes())['shots']
scene = bpy.context.scene
scene.frame_set(track[22]['mid'])
camera = scene.camera
assert camera.name == 'CAM.023' and rows[22]['shot'] == 's34_st22'
image = bpy.data.images.load(str(art))
image.pack()
slot = camera.data.background_images.new()
slot.image = image
slot.alpha = .5
slot.show_background_image = False
camera.data.show_background_images = False
camera['本条实景外观'] = sha(art)
scene['版本'] = '133 | 第一尊 · ST22 单条实景外观，继承 129 机位和状态'
scene['源场面'] = sha(parent)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest))
s = bpy.context.scene
assert len(rows) == len(track) == len(s.timeline_markers) == 80
checks = []
for index, (row, movement) in enumerate(zip(rows, track)):
    s.frame_set(movement['mid'])
    o = s.camera
    assert o.name == row['camera'] and abs(o.data.lens-row['lens']) < 1e-5
    assert (o.location-Vector(row['eye'])).length < .0001
    assert ((o.rotation_euler.to_matrix() @ Vector((0,0,-1))) - (Vector(row['target'])-o.location).normalized()).length < .0001
    for key in ('start', 'end'):
        assert json.loads(o['连续状态·'+key]) == row[key]
    if index:
        assert rows[index-1]['end'] == row['start']
    if index == 22:
        packed = o.data.background_images[-1].image.packed_file
        assert hashlib.sha256(packed.data).hexdigest() == o['本条实景外观'] == sha(art)
        assert row['start']['support'] == '西线褐叶' and row['end']['support'] == '石台1'
        assert row['end']['hammer'] == '右胯包内'
    checks.append(dict(camera=o.name,frame=movement['mid'],shot=row['shot'],lens=row['lens']))
(here/'reopen.json').write_text(json.dumps(dict(layout=sha(dest), parent=sha(parent), continuity=sha(log), plate=sha(art), cameras=checks, subject=rows[22]), ensure_ascii=False, indent=2)+'\n','utf8')
print('CAMERAS_VERIFIED',len(checks),'PLATE_VERIFIED',sha(art))
