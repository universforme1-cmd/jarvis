#!/usr/bin/env python3
# Genere data.json pour JARVIS (meme format que le snapshot embarque).
# 27 dec. 2026 : watchlist reelle de Marc (detenues + gates janv./fevr.)
# et tolerance aux echecs : un ticker en erreur ne tue plus le run.
import json, urllib.request, urllib.parse, datetime, sys

TICKERS = [
    # Detenues (15)
    'MA', 'MSFT', 'SPGI', 'BKNG', 'RDDT', 'STRL', 'FIX', 'HLNE',
    'VEEV', 'SYK', 'NFLX', 'SE', 'VRT', 'TSM', 'FLEX',
    # Gates janvier 2027
    'STX', 'LRCX', 'CLS', 'ENVA', 'NOW', 'ASML',
    # Gates fevrier-mars 2027 + portes
    'AXTI', 'CRDO', 'ATAT', 'NU', 'DLO', 'EXPE', 'CGNX', 'EME',
    'MYRG', 'MLI', 'VICR', 'VECO', 'NXPI', 'OLLI', 'BOOT', 'DXCM',
    'PODD', 'UBER',
    # Indices
    '^GSPC', '^IXIC',
]
out = {'as_of': datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'source': 'Yahoo Finance chart API via GitHub Actions',
       'series': {}, 'quotes': {}}
ok, ko = [], []
for t in TICKERS:
    try:
        url = ('https://query1.finance.yahoo.com/v8/finance/chart/'
               + urllib.parse.quote(t, safe='') + '?range=2y&interval=1d')
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        d = json.load(urllib.request.urlopen(req, timeout=30))
        r = d['chart']['result'][0]
        meta = r['meta']
        q = r['indicators']['quote'][0]
        ts = r['timestamp']
        rows = [(ts[i], q['open'][i], q['high'][i], q['low'][i],
                 q['close'][i], q['volume'][i] or 0)
                for i in range(len(ts)) if q['close'][i]]
        if len(rows) < 30:
            raise ValueError('serie trop courte (%d)' % len(rows))
        rows = rows[-320:]
        out['series'][t] = {
            'd': [int(x[0] // 86400) for x in rows],
            'o': [round(x[1], 2) for x in rows],
            'h': [round(x[2], 2) for x in rows],
            'l': [round(x[3], 2) for x in rows],
            'c': [round(x[4], 2) for x in rows],
            'v': [int(x[5] // 1000) for x in rows]}
        out['quotes'][t] = {
            'price': meta.get('regularMarketPrice'),
            'prevClose': rows[-2][4] if len(rows) > 1 else rows[-1][4],
            'dayHigh': meta.get('regularMarketDayHigh'),
            'dayLow': meta.get('regularMarketDayLow'),
            'name': meta.get('longName') or meta.get('shortName'),
            'currency': meta.get('currency') or 'USD'}
        ok.append(t)
    except Exception as e:  # un echec ne tue pas le run
        ko.append(t)
        print('ECHEC', t, ':', e, file=sys.stderr)
if not ok:
    print('Aucun ticker recupere, data.json non ecrase.', file=sys.stderr)
    sys.exit(1)
json.dump(out, open('data.json', 'w'), separators=(',', ':'))
print('data.json ecrit :', len(ok), 'tickers OK,', len(ko), 'echecs',
      ('(' + ', '.join(ko) + ')') if ko else '')
