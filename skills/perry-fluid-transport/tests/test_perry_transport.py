"""Tests for perry-fluid-transport, validated against Perry's worked example
and the handbook's equations.

- Example 1 (NPSH), Perry p. 10-23: 16 ft cold-water NPSH, propane at 55 F
  chart reduction 9.5 ft -> corrected required NPSH = 8 ft.
- Pump power units checks (Eqs. 10-49, 10-51).
- Adiabatic compression units checks (Eqs. 10-64a, 10-65a, 10-66a, 10-67).

Run: python3 tests/test_perry_transport.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import compression as cmp
import pumps


def _approx(a, b, rel=0.02):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_example1_propane_npsh():
    # Perry Example 1, p. 10-23: corrected NPSH = 8 ft (half of 16 ft)
    _approx(pumps.example1_propane_npsh(), 8.0, rel=1e-9)
    # below-half rule: chart reduction smaller than half -> deduct it
    _approx(pumps.npsh_hydrocarbon_correction(16.0, 6.0), 10.0, rel=1e-9)


def test_npsh_available_and_guard():
    # Eq. (10-54): h_ss = 10 m, h_fs = 1.5 m, vapor column 0.35 m
    _approx(pumps.npsh_available(10.0, 1.5, 0.35), 8.15, rel=1e-12)
    try:
        pumps.npsh_available(2.0, 1.5, 0.35)  # 0.15 m > 0, ok
        pumps.npsh_available(1.0, 1.5, 0.35)  # negative -> cavitation
        raise AssertionError("non-positive NPSH_A must raise")
    except ValueError as e:
        assert "cavitate" in str(e)


def test_pump_power_si_and_us():
    # Eq. (10-49): H = 50 m column, Q = 100 m3/h water -> kW ~ 13.3
    kW = pumps.pump_power_kw(50.0, 100.0, 1000.0)
    _approx(kW, 100.0 * 1000.0 * 9.806 * 50.0 / 3.6e6 / 3600.0 * 3600.0, rel=0.02)
    # direct check: rho g Q H = 1000*9.806*0.02778*50 = 13.6 kW
    _approx(kW, 1000.0 * 9.806 * (100.0 / 3600.0) * 50.0 / 1000.0, rel=0.02)
    # Eq. (10-51): H = 164 ft, Q = 440 gpm, s = 1 -> hp ~ 18.2
    hp = pumps.pump_power_hp(164.0, 440.0, 1.0)
    _approx(hp, 164.0 * 440.0 / 3960.0, rel=1e-9)
    # consistency SI vs US for the same duty (164 ft = 50 m, 440 gpm ~ 100 m3/h)
    _approx(hp * 0.7457, kW, rel=0.03)


def test_brake_power_and_efficiency():
    _approx(pumps.brake_power(13.6, 0.70), 19.43, rel=1e-3)
    try:
        pumps.brake_power(13.6, 1.2)
        raise AssertionError("efficiency > 1 must raise")
    except ValueError:
        pass


def test_adiabatic_compression_units():
    # Air: k = 1.4, MW = 28.97, T1 = 300 K, p2/p1 = 4
    H_ad = cmp.adiabatic_head(300.0, 4.0, 1.4, 28.97)
    R = 8314.0 / 28.97
    _approx(H_ad, 1.4 * R * 300.0 / 0.4 * (4.0 ** (0.4 / 1.4) - 1.0),
            rel=1e-9)
    # Discharge temperature, Eq. (10-67)
    _approx(cmp.adiabatic_discharge_temperature(300.0, 4.0, 1.4),
            300.0 * 4.0 ** (0.4 / 1.4), rel=1e-9)
    # Power from mass flow, Eq. (10-65a): W = 1 kg/s
    _approx(cmp.adiabatic_power_kw(1.0, 300.0, 4.0, 1.4, 28.97),
            H_ad / 1000.0, rel=1e-9)
    # Power from inlet volume flow, Eq. (10-66a), must be consistent with
    # (10-65a) for the same duty: Q1 = W R T1 / p1, p1 = 101.325 kPa
    p1 = 101.325
    Q1 = 1.0 * R * 300.0 / (p1 * 1000.0) * 3600.0  # m3/h (p in Pa for IG law)
    _approx(Q1, 1.0 / 1.177 * 3600.0, rel=0.01)   # ~3060 m3/h at rho=1.177
    _approx(cmp.adiabatic_power_kw_from_Q(Q1, p1, 4.0, 1.4),
            cmp.adiabatic_power_kw(1.0, 300.0, 4.0, 1.4, 28.97), rel=0.02)


def test_polytropic_exponent_recovery():
    # From Eq. (10-63) with n = 1.3: p2/p1 = 3, T2/T1 = 3^(0.3/0.3)... construct
    n_true = 1.3
    ratio = 3.0
    T1 = 300.0
    T2 = T1 * ratio ** ((n_true - 1.0) / n_true)
    n_back = cmp.polytropic_exponent_from_pressure_temperature(ratio, T2, T1)
    _approx(n_back, n_true, rel=1e-9)


def test_velocity():
    # Q = 100 m3/h in a 0.15 m pipe -> v ~ 1.57 m/s
    _approx(pumps.velocity(100.0, 0.15), 100.0 / 3600.0
            / (math.pi / 4 * 0.15**2), rel=1e-9)


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
