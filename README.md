# Forex Bias Screener

Fundamentální a COT (CFTC Legacy, Non-Commercials) bias pro 28 forexových párů z měn USD, EUR, GBP, JPY, CHF, CAD, AUD a NZD. Obsahuje kalendář zasedání centrálních bank v čase ČR (SEČ/SELČ).

- `index.html` – screener. Při otevření si načte nejnovější `data.json` z GitHub Pages a živý COT z CFTC.
- `data.json` – denně aktualizovaná data (fundamenty, COT, biasy párů, kalendář).
- `src/` – zdroje pro sestavení (`python3 src/build.py src` vytvoří `src/index.html`, `src/standalone.html` a `src/data.json`).

Data se aktualizují automaticky každý den ráno. Nejde o investiční doporučení.
