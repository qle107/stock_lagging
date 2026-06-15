"""
Core config + shared helpers for the sector statistical-arbitrage project.

Everything that more than one notebook needs lives here so the notebooks stay
short. Single-use analysis code stays inside its own notebook.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Universe
# ---------------------------------------------------------------------------
# Each notebook analyses ONE sector at a time. Change SECTOR below (or set it
# at the top of a notebook) to switch. The download notebook pulls the union of
# every sector once, so you never need to re-download when you switch.

# Lists curated to famous, actively-traded (high daily volume) names. Re-run
# notebook 01 after editing — its volume-screen cell flags any low-ADV ticker
# so you can prune further with real data.
SECTORS: dict[str, list[str]] = {
    # Mega-cap tech + popular software/security/networking names retail trades.
    # (semis live in their own group)
    "technology": [
        "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NFLX", "ORCL", "CRM", "ADBE",
        "NOW", "INTU", "IBM", "ACN", "CSCO", "PANW", "FTNT", "CRWD", "PLTR",
        "ANET", "ADSK", "WDAY", "MSI", "GLW", "SNOW", "AAOI",
    ],
    # Optical / AI-datacenter interconnect. AAOI's *real* peers live here
    # (transceivers, lasers, optical networking) plus the AI hardware complex.
    "optical": [
        "AAOI", "LITE", "COHR", "CIEN", "FN", "CLS", "ALAB",
        "NVDA", "AVGO", "MRVL", "ANET", "GLW",
    ],
    # Oil & gas (majors, E&P, services, midstream) + nuclear / clean-power and
    # uranium names. NOTE: this is a broad blend; for tighter mean-reversion use
    # the dedicated `nuclear` group below.
    "energy": [
        "XOM", "CVX", "COP", "EOG", "SLB", "MPC", "PSX", "VLO", "OXY", "WMB",
        "KMI", "OKE", "HAL", "BKR", "DVN", "FANG", "LNG",
        "CEG", "VST", "NRG", "CCJ", "OKLO", "SMR", "BWXT", "LEU",
    ],
    # Nuclear / uranium / SMR pure-play group (famous, heavily traded).
    "nuclear": [
        "CEG", "VST", "NRG", "CCJ", "OKLO", "SMR", "BWXT", "LEU",
    ],
    # Chip makers + semi-cap equipment (incl. the most-traded ADRs / AI names).
    "semiconductors": [
        "NVDA", "AMD", "AVGO", "TSM", "ASML", "ARM", "INTC", "QCOM", "TXN",
        "MU", "AMAT", "LRCX", "KLAC", "ADI", "NXPI", "MCHP", "ON", "MRVL",
        "SMCI", "TER", "SWKS", "QRVO",
    ],
    # Memory & storage (small group — good for correlation, thinner on pairs).
    # SNDK = Sandisk, spun off from WDC in Feb 2025, so it has a short history.
    "memory": [
        "MU", "WDC", "STX", "SNDK", "NTAP", "PSTG", "SMCI",
    ],
    # Space / satellite / launch.
    "space": [
        "RKLB", "ASTS", "LUNR", "RDW", "PL",
    ],
    # Quantum computing pure-plays (small, very volatile, short histories).
    "quantum": [
        "IONQ", "RGTI", "QBTS", "QUBT",
    ],
    # AI / crypto compute & cloud datacenters (many 2024-25 IPOs, short history).
    "ai_datacenter": [
        "CRWV", "NBIS", "IREN", "APLD", "WULF", "CORZ",
    ],
    # Fintech / crypto brokerage.
    "fintech": [
        "HOOD", "COIN", "SOFI", "AFRM", "PYPL",
    ],
    # Clean energy: fuel cells, solar, batteries. TE = T1 Energy (ex-FREYR).
    "clean_energy": [
        "BE", "TE", "PLUG", "BLDP", "FCEL", "FSLR", "ENPH", "RUN",
    ],
}

# The sector every analysis notebook looks at by default.
SECTOR = "ai_datacenter"

# Union of all tickers across all sectors — this is what gets downloaded once.
ALL_TICKERS: list[str] = sorted({t for tickers in SECTORS.values() for t in tickers})

# ---------------------------------------------------------------------------
# Date range
# ---------------------------------------------------------------------------
START = "2018-01-01"
END = date.today().isoformat()  # today, so re-running grabs the latest data

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
PRICES_CSV = DATA_DIR / "prices.csv"


# ---------------------------------------------------------------------------
# Helpers shared by the analysis notebooks
# ---------------------------------------------------------------------------
def tickers(sector: str = SECTOR) -> list[str]:
    """Tickers belonging to a sector."""
    return SECTORS[sector]


def load_prices(sector: str | None = None) -> pd.DataFrame:
    """Load saved adjusted-close prices from data/prices.csv.

    Returns a DataFrame indexed by date with one column per ticker. If `sector`
    is given, only that sector's columns are returned. Columns that are entirely
    missing (e.g. a ticker yfinance couldn't fetch) are dropped.
    """
    if not PRICES_CSV.exists():
        raise FileNotFoundError(
            f"{PRICES_CSV} not found. Run 01_download_data.ipynb first."
        )
    prices = pd.read_csv(PRICES_CSV, index_col=0, parse_dates=True).sort_index()
    if sector is not None:
        cols = [t for t in SECTORS[sector] if t in prices.columns]
        prices = prices[cols]
    return prices.dropna(axis=1, how="all")


def log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Daily log returns. Rows with any missing value are dropped so every
    pairwise comparison uses the same aligned dates."""
    return np.log(prices).diff().dropna(how="all")
