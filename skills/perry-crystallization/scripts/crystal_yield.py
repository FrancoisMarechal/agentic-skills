"""Yield of a crystallization process (free-water method with hydrates).

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 18,
"Yield of a Crystallization Process", p. 18-36, Example 1 (MgSO4.7H2O
cooling crystallization): for hydrated salts the calculation is made on
the basis of the hydrated solute and the "free water", which stays
constant except for evaporation.

All masses in any consistent unit (lb or kg).
"""
import math


def hydrate_fraction(x_anhydrous, MW_hydrate, MW_anhydrous):
    """Convert a weight fraction of anhydrous solute to the equivalent
    fraction of hydrated salt: x_h = x_a * MW_h/MW_a (Perry Example 1:
    0.325 * 246.49/120.38 = 0.6655)."""
    if not 0.0 < x_anhydrous < 1.0:
        raise ValueError("x_anhydrous must be a weight fraction in (0,1).")
    if MW_hydrate < MW_anhydrous:
        raise ValueError("Hydrate must be heavier than the anhydrous salt.")
    x_h = x_anhydrous * MW_hydrate / MW_anhydrous
    if x_h >= 1.0:
        raise ValueError("Hydrate-equivalent fraction exceeds 1: check the "
                         "feed composition.")
    return x_h


def yield_cooling(F_batch, x_f_anhydrous, x_sat_anhydrous,
                  MW_hydrate, MW_anhydrous, water_evaporated=0.0):
    """Crystal yield by cooling, Perry Example 1 free-water method,
    p. 18-36:

    1. feed hydrate-equivalent = F x_f MW_h/MW_a; free water = remainder;
    2. mother liquor saturated at the final temperature: hydrate
       fraction x_sat_h; dissolved hydrate = free_water_final *
       x_sat_h/(1 - x_sat_h);
    3. crystals = feed hydrate - dissolved hydrate.

    F_batch: batch mass; x_f_anhydrous: feed anhydrous weight fraction;
    x_sat_anhydrous: anhydrous solubility at the final temperature,
    as mass fraction of solution (Perry Fig. 18-56 style);
    water_evaporated: mass of water lost (Example 2, evaporative
    cooling); leaves the free-water balance.
    """
    if F_batch <= 0 or water_evaporated < 0:
        raise ValueError("Batch must be positive; evaporation non-negative.")
    x_f_h = hydrate_fraction(x_f_anhydrous, MW_hydrate, MW_anhydrous)
    x_s_h = hydrate_fraction(x_sat_anhydrous, MW_hydrate, MW_anhydrous)
    hydrate_in_feed = F_batch * x_f_h
    free_water = F_batch * (1.0 - x_f_h) - water_evaporated
    if free_water <= 0:
        raise ValueError("Free water exhausted: no mother liquor.")
    dissolved = free_water * x_s_h / (1.0 - x_s_h)
    crystals = hydrate_in_feed - dissolved
    return {
        "crystals": crystals,
        "hydrate_in_feed": hydrate_in_feed,
        "free_water": free_water,
        "dissolved_hydrate": dissolved,
        "mother_liquor": F_batch - water_evaporated - crystals,
        "yield_fraction": crystals / F_batch,
    }


def example1_mgso4():
    """Perry Example 1, p. 18-36: 10,000 lb of 32.5% MgSO4 at 120 F
    cooled to 70 F (solubility 26.3 lb/100 lb solution). Expected crystals:
    ~2750 lb."""
    return yield_cooling(
        F_batch=10000.0, x_f_anhydrous=0.325, x_sat_anhydrous=0.263,
        MW_hydrate=246.49, MW_anhydrous=120.38)
