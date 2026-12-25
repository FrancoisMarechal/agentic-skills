"""Tests for perry-membranes, validated against Perry's stated values.

- Flux unit conversions, Perry Table 22-15, p. 22-39 (exact factors);
- rejection and separation factor definitions, Eqs. (22-63)/(22-64);
- polarization Eq. (22-91) limits, Leveque Eq. (22-88) units;
- osmotic pressure anchor: Perry p. 22-50, "0.5 N ... Pi = 2.5 MPa"
  reproduced with van't Hoff at 298 K.

Run: python3 tests/test_perry_membrane.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import polarization as pol
import transport as tr


def _approx(a, b, rel=0.01):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_flux_conversions_table_22_15():
    # gfd -> lmh and gfd -> um/s, exact factors of Perry Table 22-15
    _approx(tr.convert_flux(100.0, "gfd", "lmh"), 169.76, rel=1e-4)
    _approx(tr.convert_flux(100.0, "gfd", "um_s"), 47.15, rel=1e-4)
    _approx(tr.convert_flux(100.0, "lmh", "um_s"), 27.78, rel=1e-3)
    # round trip
    _approx(tr.convert_flux(tr.convert_flux(75.0, "gfd", "lmh"),
                           "lmh", "gfd"), 75.0, rel=1e-6)


def test_solution_diffusion_flux():
    # Eq. (22-62): J = permeance x delta p
    _approx(tr.solution_diffusion_flux(1.0e-12, 2.0e5, 5.0e4),
            1.0e-12 * 1.5e5, rel=1e-12)
    # permeability and permeance, Perry p. 22-39
    P, Pz = tr.permeability(2.0e-8, 1.0e-11, 1.0e-7)  # S, D_bar, z
    _approx(P, 2.0e-19, rel=1e-12)
    _approx(Pz, 2.0e-12, rel=1e-12)


def test_rejection_and_separation_factor():
    # Eq. (22-64): C_p/C_f = 0.03 -> R = 0.97
    _approx(tr.rejection(0.03, 1.0), 0.97, rel=1e-12)
    # Eq. (22-63): alpha = (Ci/Cj)_p / (Ci/Cj)_f
    _approx(tr.separation_factor(0.9, 0.1, 0.4, 0.6), (9.0) / (0.6667),
            rel=1e-3)


def test_polarization_eq_22_91():
    # J/k = 1 doubles the driving force at the wall
    C_wall = pol.wall_concentration(C_bulk=10.0, C_perm=0.0, J=1e-6,
                                    k=1e-6)
    _approx(C_wall, 10.0 * math.e, rel=1e-6)
    # limit J/k -> 0: C_wall -> C_bulk
    _approx(pol.wall_concentration(10.0, 0.0, 1e-12, 1e-6), 10.0, rel=1e-6)
    # inversion: gel-limited flux from a wall concentration
    J = pol.gel_limited_flux(C_wall=200.0, C_perm=0.0, C_bulk=20.0,
                             k=2.0e-6)
    _approx(pol.wall_concentration(20.0, 0.0, J, 2.0e-6), 200.0, rel=1e-6)


def test_leveque_mass_transfer():
    # Eq. (22-88): k = 1.62 (V D^2/(l d))^0.33
    _approx(pol.mass_transfer_coefficient_laminar(
        V=0.5, D=3.0e-11, l=0.35, d=0.001),
        1.62 * (0.5 * 9.0e-22 / 3.5e-4) ** 0.33, rel=1e-9)
    # doubling velocity raises k by 2^0.33 ~ 1.26 (cube-root Leveque)
    k1 = pol.mass_transfer_coefficient_laminar(0.5, 3.0e-11, 0.35, 0.001)
    k2 = pol.mass_transfer_coefficient_laminar(1.0, 3.0e-11, 0.35, 0.001)
    _approx(k2 / k1, 2.0 ** 0.33, rel=1e-6)


def test_osmotic_pressure_anchor():
    # Perry p. 22-50: 0.5 N feed -> Pi ~ 2.5 MPa (NaCl, i ~ 2, 298 K)
    pi = pol.osmotic_pressure_vant_hoff(500.0, 298.0, i=2.0)
    _approx(pi / 1e6, 2.48, rel=0.02)
    # at 50% conversion the concentrate is ~2x: Pi ~ 5 MPa (Perry anchor)
    _approx(pol.osmotic_pressure_vant_hoff(1000.0, 298.0, i=2.0) / 1e6,
            4.96, rel=0.02)


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
