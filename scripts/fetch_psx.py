"""Fetch PSX Market Watch and write data/market.json for the screener.

Runs in GitHub Actions every 15 minutes during PSX trading hours.
Output rows: s=symbol, n=name, sec=sector, ix=indices, p=price, c=change %, v=volume.
"""
import json, re, sys, datetime, pathlib
import requests
from bs4 import BeautifulSoup

BASE = "https://dps.psx.com.pk"
HDRS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": BASE + "/",
    "Accept": "text/html, */*; q=0.01",
}
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "market.json"


def num(t):
    t = (t or "").replace(",", "").replace("%", "").strip()
    try:
        return float(t)
    except ValueError:
        return None


def get_html(sess):
    errors = []
    for method, path in (("GET", "/market-watch"), ("POST", "/market-watch")):
        try:
            r = sess.request(method, BASE + path, headers=HDRS, timeout=40)
            if r.ok and "<table" in r.text.lower():
                return r.text
            errors.append(f"{method} {path}: {r.status_code}")
        except requests.RequestException as e:
            errors.append(f"{method} {path}: {e}")
    raise SystemExit("Could not load market watch: " + "; ".join(errors))


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    table = None
    for t in soup.find_all("table"):
        head = " ".join(th.get_text(" ", strip=True).upper() for th in t.find_all("th"))
        if "SYMBOL" in head:
            table = t
            break
    if table is None:
        raise SystemExit("No table with a SYMBOL column found")
    heads = [th.get_text(" ", strip=True).upper() for th in table.find_all("th")]

    def col(*names):
        for i, h in enumerate(heads):
            if any(n in h for n in names):
                return i
        return -1

    I = dict(sym=col("SYMBOL"), sec=col("SECTOR"), ix=col("LISTED"), cur=col("CURRENT", "PRICE"),
             chgp=col("CHANGE (%)", "CHANGE(%)", "%"), vol=col("VOLUME"))
    rows = []
    body = table.find("tbody") or table
    for tr in body.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 3:
            continue
        cell = lambda k: tds[I[k]] if 0 <= I[k] < len(tds) else None
        c = cell("sym")
        sym = (c.get("data-search") or c.get_text(" ", strip=True)).split()[0].upper() if c else ""
        if not sym:
            continue
        name = ""
        if c:
            a = c.find(attrs={"data-title": True}) or c.find(attrs={"title": True})
            if a:
                name = a.get("data-title") or a.get("title") or ""
        ixc = cell("ix")
        ix = [x.strip().upper().replace(" ", "").replace("-", "") for x in re.split(r"[,;|]", ixc.get_text(",", strip=True))] if ixc else []
        ix = [x for x in ix if x]
        sec = cell("sec").get_text(" ", strip=True) if cell("sec") else ""
        rows.append(dict(s=sym, n=name, sec=sec.title() if sec.isupper() else sec, ix=ix,
                         p=num(cell("cur").get_text() if cell("cur") else ""),
                         c=num(cell("chgp").get_text() if cell("chgp") else ""),
                         v=num(cell("vol").get_text() if cell("vol") else "")))
    return rows


def main():
    sess = requests.Session()
    sess.get(BASE + "/", headers={"User-Agent": HDRS["User-Agent"]}, timeout=40)
    rows = parse(get_html(sess))
    if len(rows) < 100:
        sys.exit(f"Only {len(rows)} rows parsed; refusing to overwrite data")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(), "count": len(rows), "rows": rows},
                              separators=(",", ":")))
    print(f"Wrote {len(rows)} rows")


if __name__ == "__main__":
    main()
