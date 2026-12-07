# Usage: TIINGO_API_KEY=... python3 prices.py <site_dir>
# Stáhne denní OHLC 28 párů z Tiingo FX a uloží je do <site_dir>/prices.json.
# Bez klíče nebo při chybě skončí s kódem 0 a prices.json nechá beze změny (build pak použije poslední uložená data).
import json, os, sys, time, urllib.request, urllib.error
from datetime import date, timedelta

PAIRS = "EURUSD GBPUSD AUDUSD NZDUSD USDJPY USDCHF USDCAD EURGBP EURJPY EURCHF EURAUD EURNZD EURCAD GBPJPY GBPCHF GBPAUD GBPNZD GBPCAD AUDJPY AUDNZD AUDCHF AUDCAD NZDJPY NZDCHF NZDCAD CADJPY CADCHF CHFJPY".split()
DAYS = 420  # ~300 obchodních dní, stačí na SMA200 + sklon


def fetch(pair, start, token):
    url = f"https://api.tiingo.com/tiingo/fx/{pair.lower()}/prices?startDate={start}&resampleFreq=1day"
    req = urllib.request.Request(url, headers={"Authorization": f"Token {token}", "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1)); continue
            raise


def main():
    D = sys.argv[1]
    token = os.environ.get("TIINGO_API_KEY", "").strip()
    if not token:
        print("prices: TIINGO_API_KEY chybí – přeskakuji (zůstávají uložené ceny)"); return
    start = (date.today() - timedelta(days=DAYS)).isoformat()
    out, failed = {}, []
    for p in PAIRS:
        try:
            rows = fetch(p, start, token)
            # o víkendu Tiingo občas vrací svíčky s nulovým rozsahem – vyřadíme je
            bars = [[r["date"][:10], r["open"], r["high"], r["low"], r["close"]] for r in rows
                    if r.get("close") and r["high"] != r["low"]]
            if len(bars) < 60: raise ValueError(f"málo dat ({len(bars)})")
            out[p] = bars
        except Exception as e:
            failed.append(f"{p}: {e}")
        time.sleep(0.3)
    if failed: print("prices: chyby –", "; ".join(failed))
    if len(out) < len(PAIRS) // 2:
        print("prices: příliš mnoho chyb – prices.json nechávám beze změny"); return
    path = os.path.join(D, "prices.json")
    old = json.load(open(path)) if os.path.exists(path) else {}
    old.update(out)  # páry, které selhaly, si ponechají poslední data
    json.dump(old, open(path, "w"), separators=(",", ":"))
    print(f"prices: uloženo {len(out)}/{len(PAIRS)} párů, poslední svíčka {max(v[-1][0] for v in out.values())}")


if __name__ == "__main__":
    main()
