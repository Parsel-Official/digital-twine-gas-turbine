"""Tests on SYNTHETIC streams (generated here); they check the logic, they are not results."""
import numpy as np
from research.gt_drift import aci


def stream(n=4000, drift=True, seed=0):
    rng = np.random.default_rng(seed); scale = np.linspace(1, 4, n) if drift else np.ones(n)
    return rng.standard_normal(n) * scale, np.zeros(n)


def test_fixed_coverage_is_nominal_without_drift():
    y, p = stream(drift=False); c, _ = aci.fixed_interval_coverage(y, p, 1000); assert abs(c - 0.9) < 0.03


def test_fixed_coverage_falls_under_drift_and_aci_recovers_it():
    y, p = stream(drift=True); cf, wf = aci.fixed_interval_coverage(y, p, 1000); ca, wa = aci.aci_coverage(y, p, 1000)
    assert cf < 0.75 and abs(ca - 0.9) < 0.05 and wa > wf
