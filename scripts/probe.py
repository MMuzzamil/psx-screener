import requests
B="https://dps.psx.com.pk"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
s=requests.Session();s.headers.update({"User-Agent":UA,"Accept-Language":"en-US,en;q=0.9"})
for m,p,h in [("GET","/",{}),("GET","/market-watch",{}),("GET","/market-watch",{"X-Requested-With":"XMLHttpRequest","Referer":B+"/"}),("GET","/screener",{}),("GET","/timeseries/int/OGDC",{}),("GET","/indices/KSE30",{}),("GET","/listings-table/main/nc",{"X-Requested-With":"XMLHttpRequest"})]:
    try:
        r=s.request(m,B+p,headers=h,timeout=30);print(m,p,bool(h),r.status_code,len(r.text),r.headers.get("server"),repr(r.text[:160]))
    except Exception as e:print(m,p,"ERR",e)
