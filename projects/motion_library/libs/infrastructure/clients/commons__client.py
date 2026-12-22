import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import urllib.parse
import urllib.request


class CommonsClient:
    def fetch(self, page_url: str, image_width: int | None = None) -> tuple[dict, bytes, str]:
        host = urllib.parse.urlsplit(page_url).netloc
        if host in {"v.qq.com", "www.bilibili.com", "bilibili.com"}:
            return self._fetch_ytdlp(page_url)
        if host != "commons.wikimedia.org":
            return self._fetch_embedded(page_url)
        title = urllib.parse.unquote(urllib.parse.urlsplit(page_url).path.split("/wiki/", 1)[-1])
        params = {
            "action": "query", "format": "json", "formatversion": "2", "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiextmetadatafilter": "Artist|Credit|LicenseShortName|LicenseUrl|ImageDescription", "titles": title,
        }
        if image_width is not None:
            params["iiurlwidth"] = str(image_width)
        request_url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
        raw = self._get(request_url)
        data = json.loads(raw)
        page = data["query"]["pages"][0]
        info = page["imageinfo"][0]
        metadata = info.get("extmetadata", {})
        clean = lambda key: html.unescape(re.sub(r"<[^>]+>", "", metadata.get(key, {}).get("value", ""))).strip()
        return {
            "page_url": info.get("descriptionurl", page_url), "original_url": info["url"],
            "download_url": info.get("thumburl", info["url"]),
            "title": page["title"].removeprefix("File:"), "creator": clean("Artist"),
            "license": clean("LicenseShortName"), "license_url": clean("LicenseUrl"),
            "technical": {key: info[key] for key in ("width", "height", "duration") if key in info},
        }, raw, request_url

    def _fetch_ytdlp(self, page_url: str) -> tuple[dict, bytes, str]:
        executable = shutil.which("yt-dlp")
        if not executable:
            raise RuntimeError("yt-dlp not found")
        result = subprocess.run([executable, "--dump-single-json", "--skip-download", page_url], capture_output=True, check=True)
        raw = result.stdout.strip()
        data = json.loads(raw)
        download = data.get("requested_downloads", [{}])[0]
        alternatives = download.get("requested_formats") or data.get("requested_formats") or [{}]
        media_url = download.get("url") or alternatives[0].get("url") or data.get("url", "")
        if not media_url:
            raise ValueError(f"no downloadable video found: {page_url}")
        technical = {key: data[key] for key in ("width", "height", "duration") if isinstance(data.get(key), (int, float))}
        if data.get("fps"):
            technical["fps"] = str(data["fps"])
        return {
            "page_url": page_url, "original_url": media_url,
            "title": data.get("fulltitle") or data.get("title") or data.get("id") or page_url,
            "creator": data.get("uploader") or urllib.parse.urlsplit(page_url).netloc,
            "license": "未声明（仅内部研究）", "license_url": "", "technical": technical,
        }, raw, page_url

    def _fetch_embedded(self, page_url: str) -> tuple[dict, bytes, str]:
        raw = self._get(page_url)
        document = raw.decode("utf-8", errors="replace")
        candidates = re.findall(r"sources\s*:\s*\[\s*['\"]([^'\"]+)['\"]", document, re.IGNORECASE)
        candidates += re.findall(r"<source[^>]+src=['\"]([^'\"]+)['\"]", document, re.IGNORECASE)
        media_urls = [urllib.parse.urljoin(page_url, html.unescape(url)) for url in candidates]
        media_url = next((url for url in media_urls if Path(urllib.parse.urlsplit(url).path).suffix.lower() in {".mp4", ".webm", ".ogv", ".mov"}), "")
        if not media_url:
            raise ValueError(f"no supported embedded video found: {page_url}")
        match = re.search(r"<title[^>]*>(.*?)</title>", document, re.IGNORECASE | re.DOTALL)
        title = html.unescape(re.sub(r"<[^>]+>", "", match.group(1))).strip() if match else urllib.parse.urlsplit(page_url).netloc
        return {
            "page_url": page_url, "original_url": media_url, "title": title,
            "creator": urllib.parse.urlsplit(page_url).netloc,
            "license": "未声明（仅内部研究）", "license_url": "", "technical": {},
        }, raw, page_url

    def download(self, url: str, destination: Path, headers: dict | None = None) -> dict:
        temporary = destination.with_suffix(destination.suffix + ".part")
        with self._open(url, headers) as response, temporary.open("wb") as handle:
            status = response.status
            headers = {key: value for key, value in response.headers.items() if key.lower() in {"content-length", "content-type", "etag", "last-modified"}}
            for block in iter(lambda: response.read(1024 * 1024), b""):
                handle.write(block)
            handle.flush()
            os.fsync(handle.fileno())
        expected = next((int(value) for key, value in headers.items() if key.lower() == "content-length"), None)
        if expected is not None and temporary.stat().st_size != expected:
            actual = temporary.stat().st_size
            temporary.unlink()
            raise IOError(f"incomplete download: expected {expected} bytes, received {actual}")
        os.replace(temporary, destination)
        return {"url": url, "http_status": status, "headers": headers}

    @staticmethod
    def _get(url: str) -> bytes:
        with CommonsClient._open(url) as response:
            return response.read()

    @staticmethod
    def _open(url: str, headers: dict | None = None):
        request_headers = {"User-Agent": "MotionLibrary/0.1 internal-research", **(headers or {})}
        request = urllib.request.Request(url, headers=request_headers)
        return urllib.request.urlopen(request, timeout=120)
