"""Read-only public checks from a network outside the portal server."""
import gzip
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen

BASE = "https://adminnesterov.chislomania.ru"
PUBLIC = Path(__file__).resolve().parents[1] / "public"


def get(url):
    for attempt in range(3):
        start = time.monotonic()
        try:
            request = Request(url, headers={"Accept-Encoding": "gzip"})
            with urlopen(request, timeout=12) as result:
                data = result.read()
                print(url, result.status, round(time.monotonic() - start, 2), "s", len(data), "bytes", flush=True)
                if result.status != 200:
                    raise RuntimeError("Unexpected HTTP status")
                return gzip.decompress(data) if result.headers.get("Content-Encoding") == "gzip" else data
        except OSError as error:
            print(url, type(error).__name__, str(error)[:160], flush=True)
            if attempt == 2:
                raise
            time.sleep(2)


def main():
    for path in ("index.html", "app.js", "report-map.js", "admin.js", "vendor/leaflet/leaflet.js"):
        data = get(BASE + "/" + ("" if path == "index.html" else path))
        if data != (PUBLIC / path).read_bytes():
            raise RuntimeError(f"Different deployed file: {path}")
    assert json.loads(get(BASE + "/api/health"))["ok"]
    live = json.loads(get(BASE + "/api/broadcast/status"))["broadcast"]
    assert "158157030489559" not in json.dumps(live), "August recording is visible"
    assert b"loginPassword" in get(BASE + "/admin")
    get("https://chislomania.ru/")
    print("Portal files match. August recording is hidden. Both hosts responded.")


if __name__ == "__main__":
    main()
