# Forex Bias Screener – kontext pro Claude

Odpovídej česky a stručně. Repozitář je veřejný: žádné API klíče, stavy účtu ani osobní údaje.

## K čemu slouží
Týdenní až měsíční bias pro swing trading na 28 forexových párech. Čtyři faktory:

| Faktor | Zdroj | Vstupuje do skóre |
|---|---|---|
| Fundament | `src/fundamentals.json` (ručně hodnocené kategorie −2 až +2) | ano |
| COT | CFTC Legacy, Non-Commercials; index 26T a 3R (0–100) už je hotový | ano |
| Sezónnost | `src/seasonality.py`, kurzy ECB, 20 let | ne, jen kontext |
| Supply/demand | kreslí se ručně v TradingView | není ve screeneru |

Trend (SMA 50/200) a ATR z Tiingo jsou jen potvrzení, do skóre nevstupují.

## Nástroje v Claude, pokud jsou připojené
- FXMacroData: makrodata a kalendář. Část dat (hlavně mimo USD) vyžaduje placený klíč.
- TradingCalc: velikost pozice, hodnota pipu, swap, RRR. Čísla nepočítej odhadem.
- QuanterLab: backtesty na amerických akciích a ETF, ne na COT ani zónách.

## Pravidla pro úpravy
- Upravuj `src/`, ne kořenové `index.html` a `data.json`; ty generuje GitHub Actions.
- COT logika je dvakrát: v `src/build.py` a v `liveCot()` v `src/template.html`. Měň obě stejně.
- Build: `python3 src/build.py src`. Musí projít i bez `prices.json` a `seasonality.json`.
- COT má zpoždění (stav k úterý, zveřejnění obvykle v pátek). Není to vstupní signál.
- Malý vzorek vždy přiznej. Nejde o investiční doporučení.
