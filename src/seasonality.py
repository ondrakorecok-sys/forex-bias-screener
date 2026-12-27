# Usage: python3 seasonality.py <site_dir> [eurofxref-hist.zip]
# Měsíční sezónnost 28 párů z denních referenčních kurzů ECB (od 1999, bez API klíče) -> <site_dir>/seasonality.json
# Při chybě stahování skončí s kódem 0 a seasonality.json nechá beze změny.
import csv, io, json, math, os, sys, urllib.request, zipfile
from statistics import mean, median

URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
PAIRS = "EURUSD GBPUSD AUDUSD NZDUSD USDJPY USDCHF USDCAD EURGBP EURJPY EURCHF EURAUD EURNZD EURCAD GBPJPY GBPCHF GBPAUD GBPNZD GBPCAD AUDJPY AUDNZD AUDCHF AUDCAD NZDJPY NZDCHF NZDCAD CADJPY CADCHF CHFJPY".split()
CUR = ["USD", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD"]
YEARS, SHORT, MIN_YEARS = 20, 10, 15


def month_ends(blob):
    """Poslední kurz každého dokončeného měsíce: {(rok, měsíc): {měna: kurz za 1 EUR}}"""
    z = zipfile.ZipFile(io.BytesIO(blob))
    out, last = {}, {}
    for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())):
        try:
            v = {c: float(r[c]) for c in CUR}
        except (ValueError, KeyError):
            continue  # N/A
        k = (int(r["Date"][:4]), int(r["Date"][5:7]))
        if r["Date"] > last.get(k, ""):
            last[k], out[k] = r["Date"], dict(v, EUR=1.0)
    out.pop(max(out))  # nejnovější měsíc nemusí být celý
    return out


def stats(me, pair):
    b, q = pair[:3], pair[3:]
    px = {k: v[q] / v[b] for k, v in me.items()}
    res = []
    for m in range(1, 13):
        ret = []  # logaritmické výnosy v %, takže obrácený pár má přesně opačné znaménko
        for y in sorted({k[0] for k in px}):
            prev = (y, m - 1) if m > 1 else (y - 1, 12)
            if (y, m) in px and prev in px:
                ret.append(100 * math.log(px[(y, m)] / px[prev]))
        ret = ret[-YEARS:]
        s = ret[-SHORT:]
        up, n, med, med10 = sum(x > 0 for x in ret), len(ret), median(ret), median(s)
        d = 0
        if n >= MIN_YEARS:  # směr jen když souhlasí četnost, 20letý i 10letý medián
            if up / n >= 0.65 and med > 0 and med10 > 0: d = 1
            elif up / n <= 0.35 and med < 0 and med10 < 0: d = -1
        res.append(dict(up=up, n=n, avg=round(mean(ret), 2), med=round(med, 2), med10=round(med10, 2), dir=d))
    return res


def main():
    D = sys.argv[1]
    try:
        if len(sys.argv) > 2:
            blob = open(sys.argv[2], "rb").read()
        else:
            req = urllib.request.Request(URL, headers={"User-Agent": "forex-bias-screener"})
            blob = urllib.request.urlopen(req, timeout=60).read()
        me = month_ends(blob)
        if len(me) < 12 * MIN_YEARS: raise ValueError(f"málo dat ({len(me)} měsíců)")
        out = dict(asof="%d-%02d" % max(me), years=YEARS, pairs={p: stats(me, p) for p in PAIRS})
    except Exception as e:
        print("seasonality: chyba –", e, "– nechávám uložená data"); return
    json.dump(out, open(os.path.join(D, "seasonality.json"), "w"), separators=(",", ":"))
    print("seasonality: uloženo", len(PAIRS), "párů, data do", out["asof"])


if __name__ == "__main__":
    main()
