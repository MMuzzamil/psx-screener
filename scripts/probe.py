import requests,re
from bs4 import BeautifulSoup
B="https://dps.psx.com.pk"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
s=requests.Session();s.headers.update({"User-Agent":UA})
h=s.get(B+"/screener",timeout=40).text;soup=BeautifulSoup(h,"html.parser")
for t in soup.find_all("table"):
    print("TABLE",t.get("id"),t.get("class"),"rows",len(t.select("tbody tr")))
    print("HEAD",[th.get_text(" ",strip=True) for th in t.select("thead th")])
    for tr in t.select("tbody tr")[:2]:print("ROW",[ (td.get_text(" ",strip=True),{k:v for k,v in td.attrs.items() if k!="class"}) for td in tr.find_all("td")])
for sel in soup.find_all("select"):print("SELECT",sel.get("id"),sel.get("name"),[(o.get("value"),o.get_text(strip=True)) for o in sel.find_all("option")][:60])
i=s.get(B+"/indices/KSE30",timeout=30).text;sp=BeautifulSoup(i,"html.parser")
print("IDXHEAD",[th.get_text(" ",strip=True) for th in sp.select("thead th")]);tr=sp.select("tbody tr")[0];print("IDXROW",[(td.get_text(" ",strip=True),td.attrs) for td in tr.find_all("td")])
hp=BeautifulSoup(s.get(B+"/indices",timeout=30).text,"html.parser")
print("INDLINKS",sorted(set(a["href"] for a in hp.find_all("a",href=True) if a["href"].startswith("/indices/"))))
print("INDOPTS",[(o.get("value"),o.get_text(strip=True)) for o in hp.find_all("option")][:80])
