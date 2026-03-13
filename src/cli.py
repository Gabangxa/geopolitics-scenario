from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from .scenario import HormuzScenario
from .models import (
    Baseline,
    GlobalImpact,
    OilPath,
    Params,
    SAImpact,
    simulate_global_impacts,
    simulate_oil_path,
    simulate_sa_impacts,
    summarise_scenario,
)
from .causal_trace import build_causal_trace
from .data_sources import DataSourceError, fetch_brent_price, fetch_sa_cpi_and_repo


def load_config() -> tuple[Baseline, Params]:
    cfg_path = Path(__file__).resolve().parent.parent / "config" / "baselines.yaml"
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config file not found: {cfg_path}")

    with cfg_path.open("r") as f:
        data = yaml.safe_load(f)

    baseline_cfg = data["baseline"]
    params_cfg = data["params"]

    baseline = Baseline(
        brent=float(baseline_cfg["brent_usd_per_bbl"]),
        sa_cpi=float(baseline_cfg["sa_cpi_yoy_pct"]),
        sa_repo=float(baseline_cfg["sa_repo_rate_pct"]),
    )

    params = Params(
        oil_price_elasticity_to_supply=float(params_cfg["oil_price_elasticity_to_supply"]),
        hormuz_share_of_global_oil=float(params_cfg["hormuz_share_of_global_oil"]),
        reroute_fraction=float(params_cfg["reroute_fraction"]),
        global_inflation_pp_per_10pct_oil=float(params_cfg["global_inflation_pp_per_10pct_oil"]),
        g7_growth_drag_pp_per_10pct_oil=float(params_cfg["g7_growth_drag_pp_per_10pct_oil"]),
        sa_fuel_weight_in_cpi=float(params_cfg["sa_fuel_weight_in_cpi"]),
        sa_food_weight_in_cpi=float(params_cfg["sa_food_weight_in_cpi"]),
        sa_oil_to_fuel_pass_through=float(params_cfg["sa_oil_to_fuel_pass_through"]),
        sa_oil_to_food_pass_through=float(params_cfg["sa_oil_to_food_pass_through"]),
        zar_pct_change_per_10pct_oil=float(params_cfg["zar_pct_change_per_10pct_oil"]),
        zar_additional_riskoff_move_pct=float(params_cfg["zar_additional_riskoff_move_pct"]),
        sarb_hike_bias_if_cpi_above_target_pp=float(params_cfg["sarb_hike_bias_if_cpi_above_target_pp"]),
        sa_cpi_target_mid_pct=float(params_cfg["sa_cpi_target_mid_pct"]),
    )

    return baseline, params


def main() -> None:
    parser = argparse.ArgumentParser(description="Hormuz shock scenario simulator")
    parser.add_argument("--hormuz-capacity", type=float, default=0.3, help="Remaining Hormuz capacity (0-1)")
    parser.add_argument("--duration-months", type=int, default=3, help="Duration of the shock in months")
    parser.add_argument("--no-extra-risk-premium", action="store_true", help="Disable extra geopolitical risk premium")
    parser.add_argument(
        "--no-live-data",
        action="store_true",
        help="Do not attempt to fetch live Brent/CPI/repo; use config baselines only.",
    )
    args = parser.parse_args()

    baseline, params = load_config()

    # Optional: refresh key baselines from free/public data sources
    if not args.no_live_data:
        try:
            brent_live = fetch_brent_price()
            sa_cpi_live, sa_repo_live = fetch_sa_cpi_and_repo()
            baseline.brent = brent_live
            baseline.sa_cpi = sa_cpi_live
            baseline.sa_repo = sa_repo_live
        except DataSourceError as exc:
            # Fall back silently to config values, but inform the user.
            print(f"[warn] Live data fetch failed, using config baselines. Reason: {exc}")

    scenario = HormuzScenario(
        hormuz_capacity=args.hormuz_capacity,
        duration_months=args.duration_months,
        extra_risk_premium=not args.no_extra_risk_premium,
    )

    oil_path: OilPath = simulate_oil_path(baseline, scenario, params)
    global_impacts: GlobalImpact = simulate_global_impacts(oil_path, params)
    sa_impacts: SAImpact = simulate_sa_impacts(baseline, oil_path, params)

    summaries = summarise_scenario(baseline, scenario, oil_path, global_impacts, sa_impacts)

    print("\n=== Scenario ===")
    print(scenario)

    print("\n=== Key Results ===")
    print("-", summaries["oil"])
    print("-", summaries["global"])
    print("-", summaries["sa"])

    # Simple per-month table
    print("\nMonth | Brent (USD/bbl) | Oil Δ% | Global CPI Δ(pp) | G7 growth drag (pp) | SA CPI(%) | ZAR move vs baseline(%)")
    print("------|-----------------|--------|------------------|----------------------|----------|------------------------")
    for i, m in enumerate(oil_path.months):
        print(
            f"{m:5d} | "
            f"{oil_path.prices[i]:15.1f} | "
            f"{oil_path.pct_changes[i]:6.1f} | "
            f"{global_impacts.global_inflation_pp[i]:16.2f} | "
            f"{global_impacts.g7_growth_drag_pp[i]:20.2f} | "
            f"{sa_impacts.sa_cpi_path[i]:8.2f} | "
            f"{sa_impacts.zar_pct_path[i]:22.2f}"
        )

    # Causal trace
    trace = build_causal_trace(baseline, scenario, oil_path, global_impacts, sa_impacts)
    print("\n=== Causal Trace (conceptual) ===")
    for edge in trace.edges:
        print(f"{edge.source} → {edge.target}: {edge.description}")


if __name__ == "__main__":  # pragma: no cover
    main()
