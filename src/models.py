from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from .scenario import HormuzScenario


@dataclass
class Baseline:
    brent: float
    sa_cpi: float
    sa_repo: float


@dataclass
class Params:
    oil_price_elasticity_to_supply: float
    hormuz_share_of_global_oil: float
    reroute_fraction: float
    global_inflation_pp_per_10pct_oil: float
    g7_growth_drag_pp_per_10pct_oil: float
    sa_fuel_weight_in_cpi: float
    sa_food_weight_in_cpi: float
    sa_oil_to_fuel_pass_through: float
    sa_oil_to_food_pass_through: float
    zar_pct_change_per_10pct_oil: float
    zar_additional_riskoff_move_pct: float
    sarb_hike_bias_if_cpi_above_target_pp: float
    sa_cpi_target_mid_pct: float


@dataclass
class OilPath:
    months: List[int]
    prices: List[float]
    pct_changes: List[float]


@dataclass
class GlobalImpact:
    global_inflation_pp: List[float]
    g7_growth_drag_pp: List[float]


@dataclass
class SAImpact:
    sa_cpi_path: List[float]
    zar_pct_path: List[float]
    sarb_bias: str


def simulate_oil_path(baseline: Baseline, scenario: HormuzScenario, p: Params) -> OilPath:
    """Very simple structural model for oil prices under a Hormuz capacity shock.

    Steps:
    - Compute effective supply reduction from Hormuz capacity drop.
    - Map that to an approximate % price change using an elasticity.
    - Apply strongest shock in the early months, then decay.
    """

    # Effective supply loss as % of global supply
    lost_fraction = (1.0 - scenario.hormuz_capacity) * p.hormuz_share_of_global_oil
    mitigated_lost_fraction = lost_fraction * (1.0 - p.reroute_fraction)

    # Approximate % price change from supply shock
    # %ΔP ≈ k * %ΔQ, with k negative; we use magnitude only here
    pct_price_shock = -p.oil_price_elasticity_to_supply * mitigated_lost_fraction * 100.0

    # Optional extra risk premium (additive %)
    if scenario.extra_risk_premium:
        pct_price_shock += 10.0  # +10% risk premium as a toy number

    months = list(range(1, scenario.duration_months + 1))
    prices: List[float] = []
    pct_changes: List[float] = []

    for m in months:
        # Exponential decay of shock over months
        decay = 0.6 ** (m - 1)
        pct_change_m = pct_price_shock * decay
        new_price = baseline.brent * (1.0 + pct_change_m / 100.0)
        prices.append(new_price)
        pct_changes.append(pct_change_m)

    return OilPath(months=months, prices=prices, pct_changes=pct_changes)


def simulate_global_impacts(oil_path: OilPath, p: Params) -> GlobalImpact:
    infl: List[float] = []
    growth_drag: List[float] = []
    for pct in oil_path.pct_changes:
        infl.append((pct / 10.0) * p.global_inflation_pp_per_10pct_oil)
        growth_drag.append((pct / 10.0) * p.g7_growth_drag_pp_per_10pct_oil * -1.0)
    return GlobalImpact(global_inflation_pp=infl, g7_growth_drag_pp=growth_drag)


def simulate_sa_impacts(baseline: Baseline, oil_path: OilPath, p: Params) -> SAImpact:
    sa_cpi_path: List[float] = []
    zar_pct_path: List[float] = []

    for pct in oil_path.pct_changes:
        fuel_contrib = (pct / 100.0) * p.sa_oil_to_fuel_pass_through * p.sa_fuel_weight_in_cpi * 100.0
        food_contrib = (pct / 100.0) * p.sa_oil_to_food_pass_through * p.sa_food_weight_in_cpi * 100.0
        cpi_shock = fuel_contrib + food_contrib
        sa_cpi_path.append(baseline.sa_cpi + cpi_shock)

        # ZAR move: linear in oil + optional extra risk-off
        zar_move = (pct / 10.0) * p.zar_pct_change_per_10pct_oil
        if pct > 0:
            zar_move += p.zar_additional_riskoff_move_pct
        zar_pct_path.append(zar_move)

    # Simple SARB bias at the peak CPI
    peak_cpi = max(sa_cpi_path) if sa_cpi_path else baseline.sa_cpi
    gap = peak_cpi - p.sa_cpi_target_mid_pct
    if gap > p.sarb_hike_bias_if_cpi_above_target_pp:
        bias = "lean_hawkish (hold/hike bias)"
    elif gap < -p.sarb_hike_bias_if_cpi_above_target_pp:
        bias = "lean_dovish (cut bias)"
    else:
        bias = "neutral/data_dependent"

    return SAImpact(sa_cpi_path=sa_cpi_path, zar_pct_path=zar_pct_path, sarb_bias=bias)


def summarise_scenario(
    baseline: Baseline,
    scenario: HormuzScenario,
    oil_path: OilPath,
    global_impacts: GlobalImpact,
    sa_impacts: SAImpact,
) -> Dict[str, str]:
    """Create short textual summaries for reporting/CLI."""

    peak_oil = max(oil_path.prices)
    peak_oil_pct = max(oil_path.pct_changes)

    peak_global_infl = max(global_impacts.global_inflation_pp)
    peak_g7_drag = max(global_impacts.g7_growth_drag_pp)

    peak_sa_cpi = max(sa_impacts.sa_cpi_path)
    peak_zar_move = min(sa_impacts.zar_pct_path)  # more negative = weaker

    return {
        "oil": (
            f"Oil (Brent) baseline {baseline.brent:.0f} → peak {peak_oil:.0f} "
            f"(+{peak_oil_pct:.1f}%) during the Hormuz shock."
        ),
        "global": (
            f"Global inflation pressure peaks around +{peak_global_infl:.2f}pp vs baseline, "
            f"with an estimated G7 growth drag of about {peak_g7_drag:.2f}pp."
        ),
        "sa": (
            f"South Africa CPI baseline {baseline.sa_cpi:.1f}% → peak {peak_sa_cpi:.1f}% "
            f"and the ZAR weakens by roughly {abs(peak_zar_move):.1f}% vs baseline path at worst; "
            f"SARB bias: {sa_impacts.sarb_bias}."
        ),
    }
