"""Only declared purpose and actual upload bytes govern reference isolation."""
import json
from pathlib import Path

import pytest
from PIL import Image

from tools.reference_use import accepts, fingerprint, inspect_pack, isolated, policy_for


def test_usage_is_scoped_and_can_overlap():
    catalog = {"face": ["identity"], "scene": ["layout", "plate"], "proxy": ["layout"], "board": ["review"]}
    assert accepts(catalog, [("face", "identity")])
    assert accepts(catalog, [("scene", "plate"), ("scene", "layout")])
    assert accepts(catalog, [("face", "identity"), ("proxy", "layout")])
    for wrong in ["prop", "identity", "plate", "review"]:
        assert not accepts(catalog, [("proxy", wrong)])
    assert not accepts(catalog, [("board", "review")])
    assert not accepts(catalog, [("board", "identity")])
    assert not accepts(catalog, [("unregistered", "identity")])


def test_rename_and_registered_rendition(tmp_path):
    origin = tmp_path / "board.png"
    player = tmp_path / "preview.webp"
    Image.new("RGB", (80, 60), "brown").save(origin)
    with Image.open(origin) as frame:
        frame.resize((40, 30)).save(player, lossless=True)
    restricted = {fingerprint(p) for p in [origin, player]}
    assert len(restricted) == 2
    assert isolated(set(), [origin, player])
    for f in [origin, player]:
        renamed = tmp_path / "extra.jpg"
        renamed.write_bytes(f.read_bytes())
        assert not isolated(restricted, [renamed])


@pytest.mark.parametrize("use", ["identity", "layout"])
def test_package_binds_file_role_and_destination(tmp_path: Path, use: str):
    episode = tmp_path / "test"
    pack = episode / "pack"
    (pack / "upload").mkdir(parents=True)
    original = tmp_path / "face.png"
    review = tmp_path / "board.png"
    Image.new("RGB", (80, 60), "white").save(original)
    Image.new("RGB", (80, 60), "green").save(review)
    ident = fingerprint(original)
    manifest = {"key": "one", "refs": [{"kind": "image", "src": "face.png", "file": "full.png",
                                         "upload": "upload/image.jpg", "key": "model", "role": use}]}
    (pack / "full.png").write_bytes(original.read_bytes())
    upload = pack / "upload/image.jpg"
    upload.write_bytes(original.read_bytes())

    def check():
        return inspect_pack(tmp_path, episode, pack, manifest)

    assert not check()
    policy = policy_for(episode)
    policy.parent.mkdir()
    policy.write_text(json.dumps({"assets": {"face.png": {"sha256": ident, "upload": ident, "use": use,
                                     "bindings": [["model", use]], "shots": ["one"]}},
                                  "allowed": {ident: [use]}, "review": [fingerprint(review)]}), encoding="utf8")
    assert not check()
    manifest["key"] = "two"
    assert bool(check()) == (use == "layout")
    manifest["key"] = "one"
    manifest["refs"][0]["role"] = "prop"
    assert check()
    manifest["refs"][0]["role"] = use
    upload.write_bytes(review.read_bytes())
    assert check()
    upload.write_bytes(original.read_bytes())
    assert not check()
    (upload.parent / "extra.png").write_bytes(review.read_bytes())
    assert check()


def test_video_pack_denies_registered_preview_with_or_without_legacy_bindings(tmp_path):
    episode = tmp_path / 'episodes/ep03'
    folder = episode / 'pack'
    (folder / 'upload').mkdir(parents=True)
    movie = tmp_path / 'walk.mp4'
    movie.write_bytes(b'fixture')
    original = folder / movie.name
    upload = folder / 'upload/motion.mp4'
    original.write_bytes(movie.read_bytes())
    upload.write_bytes(movie.read_bytes())
    manifest = dict(key='st22', refs=[dict(kind='video', src=movie.name, file=original.name,
                    upload='upload/motion.mp4', key='walk', role='action')])
    policy = policy_for(episode)
    policy.parent.mkdir()
    sha = fingerprint(movie)
    registry = {'batchOnly': True, 'review': {sha: 'animatic.mp4'}, 'allowed': {}}
    policy.write_text(json.dumps(registry))
    assert inspect_pack(tmp_path, episode, folder, manifest)
    registry['review'].clear()
    registry['assets'] = {movie.name: dict(sha256=sha, upload=sha, use='motion', bindings=[['walk', 'action']])}
    policy.write_text(json.dumps(registry))
    assert inspect_pack(tmp_path, episode, folder, manifest)
    registry['allowed'][sha] = ['motion']
    policy.write_text(json.dumps(registry))
    assert not inspect_pack(tmp_path, episode, folder, manifest)

