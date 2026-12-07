# Forex Bias Screener

Fundamentální a COT (CFTC Legacy, Non-Commercials) bias pro 28 forexových párů z měn USD, EUR, GBP, JPY, CHF, CAD, AUD a NZD. Obsahuje kalendář zasedání centrálních bank v čase ČR (SEČ/SELČ).

- `index.html` – screener. Při otevření si načte nejnovější `data.json` z GitHub Pages a živý COT z CFTC.
- `data.json` – denně aktualizovaná data (fundamenty, COT, biasy párů, kalendář).
- `src/` – zdroje pro sestavení (`python3 src/build.py src` vytvoří `src/index.html`, `src/standalone.html` a `src/data.json`).
- `src/prices.py` – stáhne denní svíčky 28 párů z [Tiingo](https://api.tiingo.com) do `src/prices.json` (potřebuje proměnnou `TIINGO_API_KEY`). Build z nich spočítá trend (SMA 50/200), ATR 14 a jestli cena potvrzuje bias. Bez `prices.json` build funguje dál, jen bez cenových sloupců.
- `.github/workflows/prices.yml` – každý den po uzavření svíčky (a po každé změně zdrojů v `src/`) stáhne ceny, sestaví stránku a commitne `index.html`, `data.json` a `src/prices.json`. API klíč patří do *Settings → Secrets and variables → Actions* jako `TIINGO_API_KEY`.

Data se aktualizují automaticky každý den ráno. Nejde o investiční doporučení.
