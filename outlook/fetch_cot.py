# Stáhne celou historii COT (CFTC Legacy, Futures Only) pro 8 měn a 3 kovy a uloží ji do outlook/cot_history.csv.
# Stejný zdroj jako živý COT v screeneru (src/template.html), navíc zlato, stříbro a platina.
import csv, json, os, urllib.parse, urllib.request

CODES = {"099741": "EUR", "098662": "USD", "096742": "GBP", "097741": "JPY",
         "092741": "CHF", "090741": "CAD", "232741": "AUD", "112741": "NZD",
         "088691": "XAU", "084691": "XAG", "076651": "XPT"}
F = ["report_date_as_yyyy_mm_dd", "cftc_contract_market_code", "open_interest_all",
     "noncomm_positions_long_all", "noncomm_positions_short_all",
     "comm_positions_long_all", "comm_positions_short_all",
     "nonrept_positions_long_all", "nonrept_positions_short_all"]
q = {"$select": ",".join(F), "$limit": "50000", "$order": "report_date_as_yyyy_mm_dd",
     "$where": "cftc_contract_market_code in(" + ",".join(f"'{c}'" for c in CODES) + ")"}
url = "https://publicreporting.cftc.gov/resource/6dca-aqww.json?" + urllib.parse.urlencode(q)
with urllib.request.urlopen(url, timeout=120) as r:
    rows = json.load(r)
if len(rows) < 5000:
    raise SystemExit(f"COT: podezřele málo řádků ({len(rows)}), nic neukládám")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cot_history.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["date", "ccy", "oi", "nc_l", "nc_s", "c_l", "c_s", "r_l", "r_s"])
    for x in rows:
        w.writerow([x[F[0]][:10], CODES[x[F[1]].strip()]] + [int(float(x.get(k) or 0)) for k in F[2:]])
print("COT:", len(rows), "řádků,", rows[0][F[0]][:10], "až", rows[-1][F[0]][:10])
