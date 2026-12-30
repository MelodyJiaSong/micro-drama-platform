from fastapi.testclient import TestClient

from apps.api.app_factory import SpaStaticFiles
from apps.api.routes.media__route import MediaResponse


def test_only_hashed_chunks_are_immutable(tmp_path):
    assets = tmp_path / "assets"
    assets.mkdir()
    chunk = assets / "index-Ax12_z90.js"
    chunk.write_bytes(b"const version = 1")
    (assets / "plain.js").write_bytes(b"other")
    (tmp_path / "index.html").write_bytes(b"shell")
    client = TestClient(SpaStaticFiles(directory=str(tmp_path), html=True))
    url = "/assets/" + chunk.name
    response = client.get(url)
    assert response.content == chunk.read_bytes()
    assert "immutable" in response.headers["cache-control"]
    assert client.get(url, headers={"If-None-Match": response.headers["etag"]}).status_code == 304
    assert client.get(url, headers={"Range": "bytes=0-4"}).content == b"const"
    assert client.head(url).content == b""
    for path in ("/assets/plain.js", "/drama", "/assets/missing-abcdefgh.js"):
        assert "immutable" not in client.get(path).headers.get("cache-control", "")
    assert client.get("/drama").content == b"shell"


def test_media_seek_across_read_boundary(tmp_path):
    track = tmp_path / "test.wav"
    data = bytes(range(256)) * 5000
    track.write_bytes(data)
    edge = MediaResponse.chunk_size
    partial = TestClient(MediaResponse(track)).get("/", headers={"Range": f"bytes=37-{edge+98}"})
    assert partial.status_code == 206
    assert partial.headers["content-range"] == f"bytes 37-{edge+98}/{len(data)}"
    assert partial.content == data[37:edge+99]
    assert TestClient(MediaResponse(track)).get("/").content == data
