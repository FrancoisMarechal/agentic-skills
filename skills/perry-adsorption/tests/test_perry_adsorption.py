"""Tests for perry-adsorption.

Perry Sec. 16 has no fully numerical worked example for these equations,
so validation is by limit/consistency checks anchored on the handbook's
own statements:
- Langmuir Henry-law limit and saturation (Eq. 16-13, p. 16-13);
- Toth -> Langmuir for m = 1 (p. 16-13), Sips saturation;
- Polanyi potential definition (Eq. 16-21);
- partition ratio and stoichiometric capacity (Eq. 16-125, p. 16-30);
- LDF coefficient units and the solid-diffusion limit (Eq. 16-84).

Run: python3 tests/test_perry_adsorption.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import fixed_bed as fb
import isotherms as iso


def _approx(a, b, rel=1e-3):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_langmuir_limits():
    # Henry's-law region: n ~ n_s K c (Perry p. 16-13 thermodynamic limit)
    c_small = 1e-9
    _approx(iso.langmuir(c_small, 0.3, 100.0),
            iso.langmuir_henry_limit(0.3, 100.0) * c_small, rel=1e-6)
    # saturation: n -> n_s as c -> inf
    assert iso.langmuir(1e6, 0.3, 100.0) < 0.3
    _approx(iso.langmuir(1e9, 0.3, 100.0), 0.3, rel=1e-6)


def test_toth_reduces_to_langmuir():
    # Toth with m = 1 reduces to Langmuir (Perry p. 16-13)
    for p in (0.1, 1.0, 5.0):
        _approx(iso.toth(p, 0.3, 100.0, 1.0), iso.langmuir(p, 0.3, 100.0),
                rel=1e-9)


def test_sips_saturation_and_freundlich():
    _approx(iso.sips(1e12, 0.3, 100.0, 0.8), 0.3, rel=1e-9)
    _approx(iso.freundlich(2.0, 0.5, 0.6), 0.5 * 2.0**0.6, rel=1e-12)
    # Freundlich has no Henry limit: slope at c -> 0 diverges for m < 1
    assert iso.freundlich(1e-12, 0.5, 0.6) / 1e-12 > iso.freundlich(1e-6, 0.5, 0.6) / 1e-6


def test_polanyi_and_dubinin():
    # Eq. (16-21): epsilon = R T ln(P_s/p)
    eps_ads = iso.polanyi_potential(10.0, 100.0, 300.0)
    _approx(eps_ads, 8314.0 * 300.0 * math.log(10.0), rel=1e-9)
    # DR, Eq. (16-22): W/W0 = exp[-k (eps/beta)^2]
    W = iso.dubinin_radushkevich(eps_ads, 4.0e-4, 1.0e-14)
    _approx(W, 4.0e-4 * math.exp(-1.0e-14 * eps_ads**2), rel=1e-9)
    # DA with n = 2 must equal DR
    _approx(iso.dubinin_astakhov(eps_ads, 4.0e-4, 1.0e-14, 2.0),
            W, rel=1e-12)


def test_partition_ratio_and_stoichiometric_time():
    # Eq. (16-125): Lambda = rho_b n*/c*
    Lam = fb.partition_ratio(500.0, 0.20, 0.01)
    _approx(Lam, 1.0e4, rel=1e-9)
    # Stoichiometric capacity: Lambda + eps_b bed volumes (p. 16-30)
    _approx(fb.stoichiometric_bed_volumes(Lam, 0.4), 1.0e4 + 0.4, rel=1e-9)
    # t_st = (Lambda + eps_b) L/u
    _approx(fb.stoichiometric_time(1.0, 0.2, Lam, 0.4),
            (1.0e4 + 0.4) / 0.2, rel=1e-9)


def test_ldf_coefficient():
    # Eq. (16-84): solid-diffusion term 15 D_s/r_p^2
    k_solid = fb.ldf_rate_coefficient(r_p=1.0e-3, D_s=2.0e-12,
                                      Lambda=100.0)
    _approx(k_solid, 15.0 * 2.0e-12 / 1.0e-6, rel=1e-9)
    # pore-diffusion term: 15(1-eps) psi eps_p D_p/(Lambda r_p^2)
    k_pore = fb.ldf_rate_coefficient(r_p=1.0e-3, D_p=2.0e-10, eps=0.4,
                                     eps_p=0.5, Lambda=100.0)
    _approx(k_pore, 15.0 * 0.6 * 0.5 * 2.0e-10 / (100.0 * 1.0e-6), rel=1e-9)
    # combined = sum of the two mechanisms
    k_both = fb.ldf_rate_coefficient(r_p=1.0e-3, D_s=2.0e-12, D_p=2.0e-10,
                                     eps=0.4, eps_p=0.5, Lambda=100.0)
    _approx(k_both, k_solid + k_pore, rel=1e-9)


def test_bed_transfer_units():
    # NT = k_a Lambda L/u: sharpness of the breakthrough front
    NT = fb.bed_transfer_units(L=1.0, u=0.2, k_a=3.0e-2, Lambda=1.0e4)
    _approx(NT, 3.0e-2 * 1.0e4 / 0.2, rel=1e-9)
    assert NT > 100  # deep-bed constant-pattern regime, sharp front


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
