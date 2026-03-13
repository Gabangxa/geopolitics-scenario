from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .scenario import HormuzScenario
from .models import Baseline, OilPath, GlobalImpact, SAImpact


@dataclass
class CausalNode:
    id: str
    label: str


@dataclass
class CausalEdge:
    source: str
    target: str
    description: str


@dataclass
class CausalTrace:
    nodes: List[CausalNode]
    edges: List[CausalEdge]


def build_causal_trace(
    baseline: Baseline,
    scenario: HormuzScenario,
    oil_path: OilPath,
    global_impacts: GlobalImpact,
    sa_impacts: SAImpact,
) -> CausalTrace:
    """Construct a simple, human-readable causal chain for reporting."""

    nodes = [
        CausalNode("hormuz", "Hormuz capacity shock"),
        CausalNode("supply", "Effective global oil supply"),
        CausalNode("oil_price", "Oil price (Brent)"),
        CausalNode("global_infl", "Global inflation pressure"),
        CausalNode("g7_growth", "G7 growth"),
        CausalNode("sa_cpi", "South Africa CPI"),
        CausalNode("zar", "ZAR vs USD"),
        CausalNode("sarb", "SARB policy bias"),
    ]

    edges = [
        CausalEdge(
            "hormuz",
            "supply",
            "Reduced shipping capacity through Hormuz lowers effective global oil supply.",
        ),
        CausalEdge(
            "supply",
            "oil_price",
            "Tighter supply, combined with a risk premium, pushes up the Brent oil price.",
        ),
        CausalEdge(
            "oil_price",
            "global_infl",
            "Higher oil feeds into global consumer prices via fuel and transport costs.",
        ),
        CausalEdge(
            "oil_price",
            "g7_growth",
            "Higher energy costs act like a tax on consumers and firms, dragging on G7 growth.",
        ),
        CausalEdge(
            "oil_price",
            "sa_cpi",
            "In South Africa, more expensive oil raises fuel and food prices, lifting CPI.",
        ),
        CausalEdge(
            "oil_price",
            "zar",
            "Rising oil and risk-off sentiment weaken EM FX, including the rand.",
        ),
        CausalEdge(
            "sa_cpi",
            "sarb",
            "Higher CPI relative to target makes SARB more cautious about cutting, leaning hawkish.",
        ),
    ]

    return CausalTrace(nodes=nodes, edges=edges)
