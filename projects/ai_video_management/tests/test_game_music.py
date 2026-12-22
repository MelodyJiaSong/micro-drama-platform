import hashlib
import json
from pathlib import Path

from fastapi.testclient import TestClient

from libs.common.origin import BoundOrigin
from libs.common.repo_root import RepoRoot
from tests.conftest import make_app
from tests.game_capture_fixture import API, DRAMA, install_library

BASE = "http://127.0.0.1:8766"
URL = API + "/music"


def install_music(tmp_path: Path) -> None:
    base = tmp_path / DRAMA / "_internal/music"
    (base/"original").mkdir(parents=True)
    original = base/"original/031.wav"
    original.write_bytes(b"game")
    sha = hashlib.sha256(original.read_bytes()).hexdigest()
    nav = base/"navigation.json"
    nav.write_text(json.dumps({"scenePreviews":[{"id":"s32", "part":"ep05"}]}))
    (base/"catalog.json").write_text(json.dumps({
        "navigation": nav.relative_to(tmp_path).as_posix(), "inputs": {},
        "tracks": [{"id":31, "sha256":sha, "file":original.relative_to(tmp_path).as_posix()}],
        "scenes": [{"episode":"ep05","scene":"s32","game":"G032","batch":"r02",
                    "cues":[{"track":31},{"track":0},{"track":31}]}]
    }))
    for name, track in (("A",31),("B",33)):
        folder = base/"arrangements/031"/name
        folder.mkdir(parents=True)
        (folder/"music.wav").write_bytes(name.encode())
        (folder/"receipt.json").write_text(json.dumps({"track":track,"version":name,"original":sha,
            "sha256":hashlib.sha256(name.encode()).hexdigest()}))


def test_music_edition_and_scene_identity(tmp_path: Path) -> None:
    install_library(tmp_path)
    install_music(tmp_path)
    base = tmp_path / DRAMA / "_internal/music"
    nav = base/"navigation.json"
    original = base/"original/031.wav"
    app = make_app(RepoRoot(tmp_path), BoundOrigin(host="127.0.0.1",port=8766))
    client = TestClient(app,base_url=BASE,headers={"Origin":BASE})
    params = {"drama":DRAMA}
    info = client.get(URL,params=params).json()
    assert set(info["tracks"][0]["versions"]) == {"original","A"}
    edit = {**params,"episode":"ep05","scene":"s32"}
    assert client.get(URL+"/edit", params=edit).status_code == 409
    body = {**params, "track":31, "revision":info["revision"], "version":"A"}
    assert client.post(URL,json={**body,"version":"B"}).status_code == 422
    assert client.post(URL,json=body).status_code == 200
    assert client.post(URL,json=body).status_code == 409
    assert client.get(URL,params=params).json()["tracks"][0]["selected"] == "A"
    cues = client.get(URL+"/edit",params=edit).json()["cues"]
    assert cues[0] == cues[2] and cues[0]["batch"] == "r02" and cues[0]["version"] == "A"
    assert "file" not in cues[1]
    assert client.get(URL+"/edit",params={**edit,"episode":"ep01"}).status_code == 409
    nav.write_text(json.dumps({"scenePreviews":[{"id":"s32","part":"ep06"}]}))
    assert client.get(URL+"/edit",params=edit).status_code == 409
    original.write_bytes(b"mismatch")
    assert client.get(URL,params=params).json()["tracks"][0]["stale"]
    assert client.get(URL,params={"drama":"../demo"}).status_code == 404
