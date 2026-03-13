from pydantic import BaseModel, Field


class HormuzScenario(BaseModel):
    """Parameters for a Strait of Hormuz capacity shock scenario."""

    hormuz_capacity: float = Field(
        0.3, ge=0.0, le=1.0, description="Remaining effective shipping capacity through Hormuz (0–1).",
    )
    duration_months: int = Field(
        3, ge=1, le=12, description="Duration of the shock in months.",
    )
    extra_risk_premium: bool = Field(
        True, description="If true, apply an additional geopolitical risk premium to oil and EM FX.",
    )

    def __str__(self) -> str:
        return (
            f"HormuzScenario(hormuz_capacity={self.hormuz_capacity:.2f}, "
            f"duration_months={self.duration_months}, extra_risk_premium={self.extra_risk_premium})"
        )
