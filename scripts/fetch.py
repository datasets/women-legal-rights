"""Download the World Bank's Women, Business and the Law files (1.0 method) into archive/.
    python3 scripts/fetch.py        (standard library only)

Reads the links off the World Bank's download page, because the file names carry dates:
  panel.xlsx              the historical panel, report years 1971 to 2024 (9.6 MB)
  report-year-YYYY.xlsx   later editions recalculated under the 1.0 method, one report year each
Files from earlier runs stay, so a year is not lost if the page drops its link.
Stops if the page has no panel link, more than one, or a 1.0 spreadsheet it does not recognise.
Writes archive/sources.json (URL, bytes, sha256, date).
"""
import datetime, hashlib, json, pathlib, re, time, urllib.parse, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
PAGE = "https://wbl.worldbank.org/en/data/download-data"


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


links = sorted({urllib.parse.urljoin(PAGE, h) for h in re.findall(r'href="([^"]+\.xlsx)"', get(PAGE).decode("utf-8"))})
files = {}
for url in links:
    base = url.rsplit("/", 1)[1]
    if "1-0" not in base:
        continue
    year = re.search(r"WBL-?(20\d\d)-1-0-Scores", base)
    name = "panel.xlsx" if "1-0-Historical-Panel" in base else f"report-year-{year[1]}.xlsx" if year else None
    if name is None or name in files:
        raise SystemExit(f"fetch: a 1.0 file this script does not know, check it by hand: {url}")
    files[name] = url
if "panel.xlsx" not in files:
    raise SystemExit(f"fetch: no historical panel linked from {PAGE}")

meta_path = ARCHIVE / "sources.json"
known = {f["name"]: f for f in json.loads(meta_path.read_text())["files"]} if meta_path.exists() else {}
today = datetime.date.today().isoformat()
for name, url in files.items():
    body = get(url)
    if body[:2] != b"PK":
        raise SystemExit(f"fetch: {url}: not an xlsx file")
    (ARCHIVE / name).write_bytes(body)
    known[name] = {"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "retrieved": today}
    print(f"{name}: {url}: {len(body)} bytes")
meta_path.write_text(json.dumps({"page": PAGE, "userAgent": UA, "files": [known[n] for n in sorted(known)]}, indent=2) + "\n")
