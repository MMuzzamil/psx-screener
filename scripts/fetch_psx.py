"""Fetch PSX data and write data/market.json for the screener.

Sources (public pages on dps.psx.com.pk):
- /screener          every listed symbol: sector code, indices, market cap, price, change %, 1-year change, P/E, dividend yield, free float, 30-day average volume
- /indices/ALLSHR    company names and today's volume
Runs in GitHub Actions every 15 minutes during PSX trading hours.
"""
import json, re, sys, datetime, pathlib
import requests
from bs4 import BeautifulSoup

BASE = "https://dps.psx.com.pk"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "market.json"


def f(td):
    if td is None:
        return None
    v = td.get("data-order")
    if v is None:
        v = td.get_text(strip=True).replace(",", "").replace("%", "")
    try:
        return float(v)
    except ValueError:
        return None


def soup(sess, path):
    r = sess.get(BASE + path, timeout=60)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def main():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    sc = soup(s, "/screener")
    sectors = {}
    for sel in sc.find_all("select", attrs={"name": "sector"}):
        for o in sel.find_all("option"):
            if re.fullmatch(r"\d{4}", o.get("value") or ""):
                sectors[o["value"]] = o.get_text(strip=True)
    table = sc.find("table", id="screenerTable")
    if table is None:
        sys.exit("screenerTable not found")
    heads = [th.get_text(" ", strip=True).upper() for th in table.select("thead th")]

    def col(name):
        for i, h in enumerate(heads):
            if h.startswith(name):
                return i
        sys.exit(f"column {name} not found in {heads}")

    C = {k: col(n) for k, n in dict(sym="SYMBOL", sec="SECTOR", ix="LISTED IN", mcap="MARKET CAP", p="PRICE",
                                       c="CHANGE (%)", y1="1-YEAR", pe="PE RATIO", dy="DIVIDEND YIELD",
                                       ff="FREE FLOAT", av="30D VOLUME").items()}
    rows = []
    for tr in table.select("tbody tr"):
        td = tr.find_all("td")
        if len(td) < len(heads):
            continue
        sym = td[C["sym"]].get_text(strip=True).upper()
        if not sym:
            continue
        code = td[C["sec"]].get_text(strip=True)
        ix = [x.upper() for x in re.split(r"[,\s]+", td[C["ix"]].get_text(" ", strip=True)) if x]
        pe = f(td[C["pe"]])
        mcap = f(td[C["mcap"]])
        rows.append(dict(s=sym, sec=sectors.get(code, code).title(), ix=ix, p=f(td[C["p"]]), c=f(td[C["c"]]),
                         y1=f(td[C["y1"]]), pe=pe if pe else None, dy=f(td[C["dy"]]),
                         m=round(mcap / 1e9, 3) if mcap is not None else None, ff=f(td[C["ff"]]), av=f(td[C["av"]])))
    if len(rows) < 300:
        sys.exit(f"Only {len(rows)} rows parsed; refusing to overwrite data")

    # names and today's volume from the All Share index page (best effort)
    try:
        al = soup(s, "/indices/ALLSHR")
        hs = [th.get_text(" ", strip=True).upper() for th in al.select("thead th")]
        iN, iV = hs.index("NAME"), hs.index("VOLUME")
        extra = {}
        for tr in al.select("tbody tr"):
            td = tr.find_all("td")
            if len(td) > max(iN, iV):
                extra[td[0].get_text(strip=True).upper()] = (td[iN].get_text(strip=True), f(td[iV]))
        for r in rows:
            if r["s"] in extra:
                r["n"], r["v"] = extra[r["s"]]
    except Exception as e:  # names are optional
        print("names/volume skipped:", e)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                               "count": len(rows), "rows": rows}, separators=(",", ":")))
    print(f"Wrote {len(rows)} rows, {sum(1 for r in rows if r.get('n'))} with names")


if __name__ == "__main__":
    main()
