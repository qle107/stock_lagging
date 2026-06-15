# Sector Lagging Scan

A simple stock-market research project: for a chosen sector, find **which stocks are lagging the sector right now**, and judge whether that gap is likely to close — using a stationarity-correct method instead of eyeballing price.

## Why not just look at price

Raw price is **non-stationary** (it has a unit root — it trends and wanders), so comparing price levels to decide who's "behind" is unreliable. The fix is to work with a **stationary** series: regress each stock's log price on its sector, take the residual spread, confirm it's stationary with an **ADF test**, and z-score it. A stock that is lagging now (z well below 0) *and* stationary vs the sector (`adf_p < 0.05`) is a genuine laggard expected to catch up; if the spread isn't stationary, the stock has decoupled and may keep lagging.

## Sectors

Defined in `src/statarb.py` (`SECTORS`). Analyse one at a time by setting `SECTOR`:

- `technology` — mega-cap tech + popular software/security names (AAPL, MSFT, GOOGL, AMZN, META, NFLX, CRWD, PLTR, …, plus SNOW, AAOI)
- `optical` — AAOI's tight peer group: LITE, COHR, CIEN, FN, CLS, ALAB + the AI-datacenter complex (NVDA, AVGO, MRVL, ANET, GLW)
- `energy` — oil & gas majors/E&P/midstream **plus nuclear & uranium** (CEG, VST, NRG, CCJ, OKLO, SMR, BWXT, LEU)
- `nuclear` — nuclear / uranium / SMR pure-play group (tighter than energy for mean-reversion)
- `semiconductors` — chip makers + semi-cap equipment, incl. TSM, ASML, ARM, SMCI
- `memory` — memory & storage (incl. SNDK)
- `space` — launch / satellite (RKLB, ASTS, LUNR, RDW, PL)
- `quantum` — quantum-computing pure-plays (IONQ, RGTI, QBTS, QUBT)
- `ai_datacenter` — AI / crypto compute & cloud (CRWV, NBIS, IREN, APLD, WULF, CORZ)
- `fintech` — fintech / crypto brokerage (HOOD, COIN, SOFI, AFRM, PYPL)
- `clean_energy` — fuel cells / solar / batteries (BE, TE, PLUG, BLDP, FCEL, FSLR, ENPH, RUN)

> Many of the newer theme names (space, quantum, ai_datacenter) are recent IPOs and very volatile, so their stationarity / mean-reversion stats are computed on short histories and are less reliable — treat with caution.

Lists are curated to famous, actively-traded names. Notebook 01's last cell screens average daily dollar volume and flags anything thinly traded so you can prune with real data.

## Layout

```
.
├── data/                          # prices.csv lands here (git-ignored)
├── src/
│   └── statarb.py                 # tickers, dates, paths, shared helpers
├── notebooks/
│   ├── 01_download_data.ipynb     # yfinance -> data/prices.csv (all sectors)
│   └── 02_lagging_vs_sector.ipynb # the analysis: who is lagging the sector, and is it stationary
├── requirements.txt
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
jupyter lab        # or: jupyter notebook
```

## Usage

1. Run **`01_download_data.ipynb`** once. It downloads every sector's tickers and writes `data/prices.csv`. Re-run it whenever you want fresh data or after adding tickers to `src/statarb.py`.
2. Pick a sector: set `SECTOR` in `src/statarb.py` (e.g. `"technology"`, `"optical"`, `"energy"`). The notebook reloads that file, so a plain re-run picks up the change — no kernel restart needed.
3. Run **`02_lagging_vs_sector.ipynb`**.

## What notebook 02 produces

- A ranked table of every stock: `ret_corr` (how tied it is to the sector), `adf_p` (is the spread stationary / mean-reverting?), `current_z` (how far it's lagging or leading right now), and a plain-English `verdict`.
- A bar chart of current z across the sector — who's lagging at a glance.
- A drill-down on the biggest laggard: its price vs the sector index, and its stationary spread z-score with today marked.

## Caveats

This is a research tool, not a tradeable strategy. The regression beta uses the full sample (look-ahead); there are no transaction costs; and a low `adf_p` confirms historical mean-reversion, not a guarantee it continues. For a real signal, estimate beta on a rolling/walk-forward basis and test out-of-sample.

## Note

Notebooks 02–05 from the earlier version (`02_correlation_similarity`, `03_lead_lag`, `04_cointegration_pairs`, `05_current_dislocation`) have been merged into `02_lagging_vs_sector.ipynb` and can be deleted.
