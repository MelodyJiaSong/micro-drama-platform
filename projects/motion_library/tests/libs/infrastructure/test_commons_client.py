from libs.infrastructure.clients.commons__client import CommonsClient


def test_embedded_video_page_preserves_page_and_direct_media_url(monkeypatch):
    document = """<!doctype html><html><head><title>Wudang Xuanwu Staff</title></head>
    <body><script>TCPlayer('player', {sources: ['https://cdn.example.org/wudang.mp4']});</script></body></html>"""
    monkeypatch.setattr(CommonsClient, "_get", staticmethod(lambda url: document.encode()))

    info, raw, request_url = CommonsClient().fetch("https://school.example.org/forms/8152.html")

    assert info["original_url"] == "https://cdn.example.org/wudang.mp4"
    assert info["title"] == "Wudang Xuanwu Staff"
    assert info["creator"] == "school.example.org"
    assert info["license"] == "未声明（仅内部研究）"
    assert raw == document.encode()
    assert request_url == "https://school.example.org/forms/8152.html"


def test_embedded_video_page_rejects_missing_supported_video(monkeypatch):
    monkeypatch.setattr(CommonsClient, "_get", staticmethod(lambda url: b"<html><title>No video</title></html>"))

    try:
        CommonsClient().fetch("https://school.example.org/empty")
    except ValueError as error:
        assert "no supported embedded video" in str(error)
    else:
        raise AssertionError("missing video must not become a source")


def test_download_rejects_truncated_response_and_removes_partial_file(tmp_path, monkeypatch):
    import io

    class Response(io.BytesIO):
        status = 200
        headers = {"Content-Length": "100", "Content-Type": "video/mp4"}

    monkeypatch.setattr(CommonsClient, "_open", staticmethod(lambda url, headers=None: Response(b"short")))
    destination = tmp_path / "original.mp4"

    try:
        CommonsClient().download("https://cdn.example.org/truncated.mp4", destination)
    except IOError as error:
        assert "expected 100 bytes, received 5" in str(error)
    else:
        raise AssertionError("truncated response must fail")
    assert not destination.exists()
    assert not destination.with_suffix(".mp4.part").exists()


def test_ytdlp_video_page_preserves_metadata_and_download_url(monkeypatch):
    import json

    payload = {
        "id": "film-1", "title": "Wuxia clip", "uploader": "studio",
        "duration": 12.5, "width": 1280, "height": 720, "fps": 25,
        "requested_downloads": [{"url": "https://cdn.example.org/film.mp4"}],
    }
    class Result:
        stdout = json.dumps(payload).encode()
    monkeypatch.setattr("libs.infrastructure.clients.commons__client.shutil.which", lambda name: "C:/tools/yt-dlp.exe")
    monkeypatch.setattr("libs.infrastructure.clients.commons__client.subprocess.run", lambda *args, **kwargs: Result())

    info, raw, _ = CommonsClient().fetch("https://v.qq.com/x/page/film-1.html")

    assert info["title"] == "Wuxia clip"
    assert info["creator"] == "studio"
    assert info["original_url"] == "https://cdn.example.org/film.mp4"
    assert info["technical"]["fps"] == "25"
    assert json.loads(raw) == payload


def test_ytdlp_accepts_separate_video_only_format(monkeypatch):
    import json

    payload = {
        "id": "film-2", "title": "Separated streams",
        "requested_downloads": [{"requested_formats": [{"url": "https://cdn.example.org/video.m4s", "vcodec": "avc1"}]}],
    }
    class Result:
        stdout = json.dumps(payload).encode()
    monkeypatch.setattr("libs.infrastructure.clients.commons__client.shutil.which", lambda name: "yt-dlp")
    monkeypatch.setattr("libs.infrastructure.clients.commons__client.subprocess.run", lambda *args, **kwargs: Result())

    info, _, _ = CommonsClient().fetch("https://www.bilibili.com/video/film-2/")

    assert info["original_url"] == "https://cdn.example.org/video.m4s"


def test_commons_image_can_use_official_thumbnail_without_losing_original_url(monkeypatch):
    import json

    payload = {"query": {"pages": [{
        "title": "File:Form.jpg",
        "imageinfo": [{
            "url": "https://upload.example.org/Form.jpg",
            "thumburl": "https://upload.example.org/thumb/1800px-Form.jpg",
            "descriptionurl": "https://commons.wikimedia.org/wiki/File:Form.jpg",
            "width": 4000, "height": 3000,
            "extmetadata": {},
        }],
    }]}}
    requested = []
    def get(url):
        requested.append(url)
        return json.dumps(payload).encode()
    monkeypatch.setattr(CommonsClient, "_get", staticmethod(get))

    info, _, _ = CommonsClient().fetch("https://commons.wikimedia.org/wiki/File:Form.jpg", image_width=1800)

    assert "iiurlwidth=1800" in requested[0]
    assert info["original_url"] == "https://upload.example.org/Form.jpg"
    assert info["download_url"] == "https://upload.example.org/thumb/1800px-Form.jpg"
