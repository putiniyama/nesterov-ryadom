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
                compressed = result.headers.get("Content-Encoding") == "gzip"
                if url == BASE + "/document-pages.js" and not compressed:
                    raise RuntimeError("PDF search index was sent without gzip")
                return gzip.decompress(data) if compressed else data
        except OSError as error:
            print(url, type(error).__name__, str(error)[:160], flush=True)
            if attempt == 2:
                raise
            time.sleep(2)


def main():
    for path in ("index.html", "app.js", "document-pages.js", "shared.css", "portal.css",
                 "report-map.js", "admin.js", "admin.css", "vendor/leaflet/leaflet.js"):
        data = get(BASE + "/" + ("" if path == "index.html" else path))
        if data != (PUBLIC / path).read_bytes():
            raise RuntimeError(f"Different deployed file: {path}")
    for query in ("section=docs", "section=people", "section=report", "document=1224", "department=1"):
        if get(BASE + "/?" + query) != (PUBLIC / "index.html").read_bytes():
            raise RuntimeError(f"Different entry point for {query}")
    catalog = json.loads(get(BASE + "/api/catalog"))
    numbers = {row["num"] for row in catalog["documents"]}
    assert {"1526", "1495", "1441", "1493", "1408", "1407", "1224", "1003", "170"} <= numbers
    assert len(catalog["departments"]) >= 9
    for guide in catalog["guides"]:
        if guide["locality"] == "Нестеров" and guide["title"] == "Исторический центр Нестерова":
            assert "ПлатФорма" not in guide["summary"], "Old school name in the Nesterov guide"
    for pdf in sorted((PUBLIC / "files").glob("*.pdf")):
        if get(BASE + "/files/" + pdf.name) != pdf.read_bytes():
            raise RuntimeError(f"Different PDF on portal: {pdf.name}")
    print("Public entry points, departments, decrees and PDF copies OK.")
    assert json.loads(get(BASE + "/api/health"))["ok"]
    live = json.loads(get(BASE + "/api/broadcast/status"))["broadcast"]
    assert "158157030489559" not in json.dumps(live), "August recording is visible"
    admin = get(BASE + "/admin")
    assert admin == (PUBLIC / "admin.html").read_bytes()
    assert b"loginPassword" in admin and b"deleteTicketBtn" in admin
    if live["status"] != "scheduled":
        assert not live["questionsOpen"], "Questions open without an announcement"
    get("https://chislomania.ru/")
    print("Portal files match. August recording is hidden. Both hosts responded.")


if __name__ == "__main__":
    main()
