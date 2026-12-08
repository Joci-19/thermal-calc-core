import unittest
from heating import (
    calculate_fuel_cost,
    compare_heating_options,
    DEFAULT_FUELS,
    estimate_annual_heat_kwh,
)


class TestHeatingCalculations(unittest.TestCase):
    def test_estimate_annual_heat_kwh(self):
        heat = estimate_annual_heat_kwh(area_m2=80, specific_heat_kwh_per_m2_year=100, heating_share=0.5)
        self.assertEqual(heat, 4000.0)

    def test_calculate_fuel_cost(self):
        res = calculate_fuel_cost(delivered_heat_kwh=3075.0, fuel=DEFAULT_FUELS["firewood"], price_per_unit=0.20, efficiency=0.75)
        self.assertEqual(res["units_needed"], 1000.0)
        self.assertEqual(res["total_cost"], 200.0)

    def test_compare_heating_options(self):
        comp = compare_heating_options(area_m2=90, heating_share=0.6)
        self.assertGreater(comp["delivered_heat_kwh"], 0)
        self.assertIn("estimated_savings", comp)


if __name__ == "__main__":
    unittest.main()
