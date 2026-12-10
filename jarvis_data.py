#!/usr/bin/env python3
# Genere data.json pour JARVIS (meme format que le snapshot embarque).
import json, urllib.request, urllib.parse, datetime

TICKERS = ['MA','MSFT','BKNG','EME','ASML','LRCX','CGNX','EXPE','AGX','STX','^GSPC','^IXIC']
out = {'as_of': datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'source': 'Yahoo Finance chart API via GitHub Actions',
       'series': {}, 'quotes': {}}
for t in TICKERS:
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(t, safe="")}?range=2y&interval=1d'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    r = d['chart']['result'][0]; meta = r['meta']
    q = r['indicators']['quote'][0]; ts = r['timestamp']
    rows = [(ts[i], q['open'][i], q['high'][i], q['low'][i], q['close'][i],
             q['volume'][i] or 0) for i in range(len(ts)) if q['close'][i]]
    rows = rows[-320:]
    out['series'][t] = {'d': [int(x[0]//86400) for x in rows],
        'o': [round(x[1],2) for x in rows], 'h': [round(x[2],2) for x in rows],
        'l': [round(x[3],2) for x in rows], 'c': [round(x[4],2) for x in rows],
        'v': [int(x[5]//1000) for x in rows]}
    out['quotes'][t] = {'price': meta.get('regularMarketPrice'),
        'prevClose': rows[-2][4], 'dayHigh': meta.get('regularMarketDayHigh'),
        'dayLow': meta.get('regularMarketDayLow'), 'name': meta.get('longName')}
json.dump(out, open('data.json','w'), separators=(',',':'))
print('data.json ecrit :', ', '.join(TICKERS))
