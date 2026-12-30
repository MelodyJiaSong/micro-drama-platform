from code import *
edit("tools/tests/test_asset_registry.py",('match="环境包缺少"','match="views"'))
p=Path("projects/ai_video_management/tests/test_video_review.py")
with p.open("a",encoding="utf8") as fp:fp.write('''

def test_home_reports_each_file_without_hiding_other_assets(tmp_path, monkeypatch):
    import hashlib
    from types import SimpleNamespace
    monkeypatch.setattr(review, "ROOT", tmp_path)
    item = SimpleNamespace(path="ai_videos/demo/room.blend", sha256=hashlib.sha256(b"original").hexdigest())
    target = tmp_path / item.path
    target.parent.mkdir(parents=True)
    assert route._file_state(item) == "missing"
    target.write_bytes(b"original")
    assert route._file_state(item) == "ready"
    target.write_bytes(b"changed")
    assert route._file_state(item) == "invalid"
    item.path = "ai_videos/demo/../room.blend"
    assert route._file_state(item) == "invalid"
''')

