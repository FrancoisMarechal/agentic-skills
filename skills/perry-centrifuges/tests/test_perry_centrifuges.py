"""Tests for perry-centrifuges, validated against Perry's worked example
(Sec. 18, pp. 18-107/18-111/18-112).

- Ekman-layer anchor: water (1e-6 m2/s) at 3000 rpm -> 0.05 mm (p. 18-107);
- G-level machine ranges (100g basket to 15,000g disk, p. 18-107);
- Perry's calcium carbonate example (p. 18-112): G/g = 2667,
  phi_ss = 0.13, phi_max = 0.26, eps_c = 0.52, r_L = 0.0508,
  r_b = 0.1016 m, V_gs = 1.31e-6 m/s:
  - interfaces from the printed table reproduced by Eqs. (18-102)/
    (18-105) at each of its phi_s values;
  - solids balance across the three layers closes;
  - completion: phi_s* ~ 0.04, t* = 7.65 s vs printed 7.6 s, meeting
    radius 0.091 m vs printed 0.091 m.

Run: python3 tests/test_perry_centrifuges.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import centrifugation as cf


def _approx(a, b, rel=0.02):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


# ---- Perry example data (pp. 18-111/18-112) ----------------------------
G_G = 2667.0
PHI_SS, PHI_MAX, EPS_C = 0.13, 0.26, 0.52
R_L, R_B = 0.0508, 0.1016
V_GS = 1.31e-6
# printed table rows: (phi_s, r_s printed, r_c printed)
TABLE = [(0.13, 0.051, 0.102),
         (0.1196, 0.053, 0.100),
         (0.0754, 0.067, 0.095),
         (0.0416, 0.091, 0.091)]


def test_g_level_forms_agree():
    # Eq. (18-78) vs Eq. (18-79): Omega = 2 pi rpm/60, D = 2r
    rpm, D = 3000.0, 0.2
    g78 = cf.g_level(2.0 * math.pi * rpm / 60.0, D / 2.0)
    g79 = cf.g_level_from_rpm(rpm, D)
    _approx(g78, g79, rel=0.01)   # constant 0.000559 is rounded
    # machine ranges (p. 18-107)
    assert cf.g_level_from_rpm(900.0, 0.6) < 500.0    # slow basket
    assert cf.g_level_from_rpm(8000.0, 0.22) > 7000.0  # disk region


def test_ekman_layer_anchor():
    # water at 3000 rpm -> ~0.05 mm (Perry p. 18-107)
    Omega = 2.0 * math.pi * 3000.0 / 60.0
    _approx(cf.ekman_layer(1.0e-6, Omega) * 1e3, 0.056, rel=0.05)
    # Ekman number small, Rossby order 1 (p. 18-107)
    assert cf.ekman_number(1e-6, Omega, 0.05) < 1e-4
    assert 0.01 < cf.rossby_number(1.0, Omega, 0.05) < 1.0  # "small, to order 1"


def test_stokes_velocity_units():
    # Eq. (18-100): V_t = Omega^2 r (d_rho) d^2/(18 mu)
    v = cf.stokes_velocity_centrifugal(314.0, 0.1, 2600.0, 1000.0,
                                       5.0e-6, 1.0e-3)
    _approx(v, 314.0**2 * 0.1 * 1600.0 * 25e-12 / 0.018, rel=1e-9)
    assert v > 0


def test_example_interfaces_table():
    for phi_s, r_s_print, r_c_print in TABLE:
        r_s = cf.slurry_liquid_interface(R_L, PHI_SS, phi_s)
        r_c = cf.cake_slurry_interface(R_B, EPS_C, PHI_SS, phi_s)
        _approx(r_s * 1e3, r_s_print * 1e3, rel=0.02)
        _approx(r_c * 1e3, r_c_print * 1e3, rel=0.02)


def test_example_solids_balance():
    # solids are conserved across the three layers:
    # phi_ss (r_b^2 - r_L^2) = phi_s (r_c^2 - r_s^2) + eps_c (r_b^2 - r_c^2)
    lhs = PHI_SS * (R_B**2 - R_L**2)
    for phi_s, _, _ in TABLE[1:]:
        r_s = cf.slurry_liquid_interface(R_L, PHI_SS, phi_s)
        r_c = cf.cake_slurry_interface(R_B, EPS_C, PHI_SS, phi_s)
        rhs = phi_s * (r_c**2 - r_s**2) + EPS_C * (R_B**2 - r_c**2)
        _approx(rhs, lhs, rel=0.01)


def test_example_completion():
    phi_star = cf.completion_concentration(PHI_SS, EPS_C, R_B, R_L)
    _approx(phi_star, 0.04, rel=0.02)
    t_star = cf.completion_time(PHI_MAX, PHI_SS, phi_star, R_B, G_G,
                                 V_GS)
    _approx(t_star, 7.65, rel=0.02)      # printed 7.6 s
    # the interfaces meet at r ~ 0.091 m (printed 0.091)
    r_meet = cf.slurry_liquid_interface(R_L, PHI_SS, phi_star)
    _approx(r_meet * 1e3, 91.0, rel=0.01)


def test_cake_yield_stress_units():
    # Eq. (18-101): tau = 0.5 (rho_rod L/h - rho_L) g r_rod
    tau = cf.cake_yield_stress(2700.0, 0.05, 0.004, 1000.0, 0.001)
    _approx(tau, 0.5 * (2700.0 * 12.5 - 1000.0) * 9.81 * 0.001,
            rel=1e-9)


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
