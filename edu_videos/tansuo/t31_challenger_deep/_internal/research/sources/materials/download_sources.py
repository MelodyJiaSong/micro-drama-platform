from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "assets" / "references"
OUT.mkdir(parents=True, exist_ok=True)
SOURCES = [
    {
        "id": "M01",
        "filename": "noaa_ncei_mariana_bathymetry_1200.jpg",
        "url": "https://www.ncei.noaa.gov/sites/default/files/styles/max_1300x1300/public/sites/default/files/mariana-trench-1200x480.jpg?itok=rP2sP2Bf",
        "page": "https://www.ncei.noaa.gov/news/planet-postcard-mariana-trench",
    },
    {
        "id": "M02",
        "filename": "noaa_crossota_enigma_3700m.jpg",
        "url": "https://www.fisheries.noaa.gov/s3/styles/media_750_x500/s3/2021-02/750x500-jellyfish-enigma-seamount-mtmnm-NOAA.jpg?itok=MtYn7fHz",
        "page": "https://www.fisheries.noaa.gov/pacific-islands/habitat-conservation/mariana-trench-marine-national-monument",
    },
    {
        "id": "M03",
        "filename": "noaa_crossota_enigma_3700m_sd.mp4",
        "url": "https://oceanexplorer.noaa.gov/wp-content/uploads/2018/07/0424-jelly-640x360-1.mp4",
        "page": "https://oceanexplorer.noaa.gov/multimedia/video-playlist-best-jellyfish/",
    },
    {
        "id": "M04",
        "filename": "noaa_ncei_mariana_rocky_exaggerated.mp4",
        "url": "https://www.ngdc.noaa.gov/mgg/image/mobile_device_images/mariana/marianarocky_iP.mp4",
        "page": "https://www.ngdc.noaa.gov/mgg/image/mobile_device_images/",
    },
]


def main() -> None:
    receipts = []
    for source in SOURCES:
        target = OUT / source["filename"]
        receipt = {**source, "fetched_at": datetime.now(timezone.utc).isoformat()}
        try:
            if target.is_file():
                payload = target.read_bytes()
                receipt["status"] = "existing_file_verified"
            else:
                response = requests.get(source["url"], timeout=55)
                response.raise_for_status()
                payload = response.content
                if "text/html" in response.headers.get("Content-Type", ""):
                    raise ValueError("Expected media, received HTML")
                target.write_bytes(payload)
                receipt.update(status="downloaded", content_type=response.headers.get("Content-Type"))
            receipt.update(path=str(target.relative_to(ROOT)).replace("\\", "/"), bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
        except Exception as error:
            receipt.update(status="failed", error=str(error))
        receipts.append(receipt)
        print(source["id"], receipt["status"], receipt.get("bytes", 0), flush=True)
        (Path(__file__).parent / "download_receipts.json").write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
