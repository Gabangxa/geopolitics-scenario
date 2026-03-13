"""Lightweight wrappers for free/public data sources.

These are intentionally minimal and can be swapped out later.
Currently they:
- Fetch current/near-real-time Brent price (or a proxy)
- Fetch South Africa CPI and policy rate from a public API (placeholder endpoints)

NOTE: Endpoints here are examples; you may want to replace them with
real keys/URLs you control or local caches to avoid rate limits.
"""

from __future__ import annotations

import requests


class DataSourceError(RuntimeError):
    pass


def fetch_brent_price() -> float:
    """Fetch latest Brent price (USD/bbl) from a free API.

    This uses a placeholder endpoint; replace with your preferred source.
    Returns a float price; raises DataSourceError on failure.
    """

    # Example using a public commodity API endpoint (you should swap this
    # for whatever free source you actually want to use or a local proxy).
    url = "https://api.brentapi.example.com/latest"  # placeholder
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        price = float(data["price"])
        return price
    except Exception as exc:  # broad catch, we re-wrap into DataSourceError
        raise DataSourceError(f"Failed to fetch Brent price: {exc}") from exc


def fetch_sa_cpi_and_repo() -> tuple[float, float]:
    """Fetch latest South Africa CPI (y/y %) and repo rate (%).

    Uses placeholder/statistical API endpoints; adjust to your actual
    chosen source (e.g. IMF, World Bank, SARB stats, local mirror).
    """

    # Placeholder URLs; replace with real ones or your own gateway.
    cpi_url = "https://api.sastats.example.com/cpi_latest"
    repo_url = "https://api.sastats.example.com/repo_rate_latest"

    try:
        cpi_resp = requests.get(cpi_url, timeout=5)
        cpi_resp.raise_for_status()
        repo_resp = requests.get(repo_url, timeout=5)
        repo_resp.raise_for_status()

        cpi_data = cpi_resp.json()
        repo_data = repo_resp.json()

        cpi = float(cpi_data["value"])
        repo = float(repo_data["value"])
        return cpi, repo
    except Exception as exc:
        raise DataSourceError(f"Failed to fetch SA CPI/repo: {exc}") from exc
