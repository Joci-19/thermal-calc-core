from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class FuelSpec:
    name: str
    unit: str
    kwh_per_unit: float
    default_price_per_unit: float
    default_efficiency: float  # 0.0 - 1.0


DEFAULT_FUELS: Dict[str, FuelSpec] = {
    "natural_gas": FuelSpec(
        name="Natural Gas",
        unit="m3",
        kwh_per_unit=9.44,
        default_price_per_unit=0.35,
        default_efficiency=0.90,
    ),
    "firewood": FuelSpec(
        name="Firewood",
        unit="kg",
        kwh_per_unit=4.10,
        default_price_per_unit=0.18,
        default_efficiency=0.75,
    ),
    "wood_briquette": FuelSpec(
        name="Wood Briquette",
        unit="kg",
        kwh_per_unit=4.80,
        default_price_per_unit=0.22,
        default_efficiency=0.80,
    ),
}


def estimate_annual_heat_kwh(
    area_m2: float,
    specific_heat_kwh_per_m2_year: float = 110.0,
    heating_share: float = 1.0,
) -> float:
    """Estimate annual delivered heat demand in kWh."""
    if area_m2 <= 0:
        raise ValueError("area_m2 must be positive")
    if specific_heat_kwh_per_m2_year <= 0:
        raise ValueError("specific_heat_kwh_per_m2_year must be positive")
    if not (0.0 < heating_share <= 1.0):
        raise ValueError("heating_share must be within (0.0, 1.0]")

    return area_m2 * specific_heat_kwh_per_m2_year * heating_share


def calculate_fuel_cost(
    delivered_heat_kwh: float,
    fuel: FuelSpec,
    price_per_unit: float | None = None,
    efficiency: float | None = None,
) -> dict:
    """Calculate required fuel units and estimated cost for a given heat demand."""
    if delivered_heat_kwh < 0:
        raise ValueError("delivered_heat_kwh cannot be negative")

    eff = efficiency if efficiency is not None else fuel.default_efficiency
    price = price_per_unit if price_per_unit is not None else fuel.default_price_per_unit

    if not (0.05 <= eff <= 1.0):
        raise ValueError("efficiency must be between 0.05 and 1.0")
    if price < 0:
        raise ValueError("price_per_unit cannot be negative")

    useful_kwh_per_unit = fuel.kwh_per_unit * eff
    units_needed = delivered_heat_kwh / useful_kwh_per_unit
    total_cost = units_needed * price

    return {
        "fuel": fuel.name,
        "unit": fuel.unit,
        "units_needed": round(units_needed, 2),
        "total_cost": round(total_cost, 2),
        "effective_kwh_per_unit": round(useful_kwh_per_unit, 3),
    }


def compare_heating_options(
    area_m2: float,
    baseline_fuel_key: str = "natural_gas",
    alternative_fuel_key: str = "firewood",
    specific_heat_kwh_per_m2_year: float = 110.0,
    heating_share: float = 1.0,
) -> dict:
    """Compare baseline and alternative heating fuel costs and savings."""
    heat_kwh = estimate_annual_heat_kwh(
        area_m2=area_m2,
        specific_heat_kwh_per_m2_year=specific_heat_kwh_per_m2_year,
        heating_share=heating_share,
    )
    baseline = calculate_fuel_cost(heat_kwh, DEFAULT_FUELS[baseline_fuel_key])
    alternative = calculate_fuel_cost(heat_kwh, DEFAULT_FUELS[alternative_fuel_key])
    savings = round(baseline["total_cost"] - alternative["total_cost"], 2)

    return {
        "delivered_heat_kwh": round(heat_kwh, 2),
        "baseline": baseline,
        "alternative": alternative,
        "estimated_savings": savings,
    }
