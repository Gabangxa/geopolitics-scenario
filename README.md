# Geopolitics Scenario – Hormuz Shock MVP

Small, explainable scenario engine for geopolitical shocks.

Current focus: **3‑month Strait of Hormuz capacity shock** and its impact on:
- Global oil prices
- A simple global inflation & growth pressure proxy
- South Africa: CPI, ZAR, and SARB policy bias

## Installation

From this folder:

```bash
python -m venv .venv
source .venv/bin/activate  # on Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

## Usage

By default the CLI will **try to refresh baselines from free data sources** (Brent, SA CPI/repo) and fall back to `config/baselines.yaml` if that fails.

Run the default Hormuz 3‑month scenario:

```bash
python -m geopolitics_scenario.cli
```

Or with explicit parameters and without hitting live data:

```bash
python -m geopolitics_scenario.cli \
  --hormuz-capacity 0.3 \
  --duration-months 3 \
  --no-live-data
```

This will print:
- The simulated oil price path
- Global inflation / growth pressure indices
- South Africa CPI, ZAR move estimate, and SARB bias
- A simple causal trace explaining the chain from shock → outcomes
