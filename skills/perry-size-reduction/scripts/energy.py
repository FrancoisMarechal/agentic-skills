"""Energy laws of size reduction (Kick, Rittinger, Bond) and work indices.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 20,
"Principles of Size Reduction" (Richard H. Snow), "Energy Laws",
pp. 20-13 to 20-14, Eqs. (20-10) to (20-14) and Table 20-4 (p. 20-14).

Units follow Perry: E in kWh per unit weight of material ground, sizes in
micrometers in the Bond equation as printed, work index in kWh/ton
(Perry: "work required to reduce a unit weight from a theoretical infinite
size to 80 percent passing 100 um").
"""


def walker_general(x_feed, x_product, c, n):
    """General Walker energy law, Perry Eq. (20-10), p. 20-13.

        dE = -C dX / X^n
    integrated between feed and product sizes. For n = 1 this is Kick's
    law, Eq. (20-11): E = C log(X_F/X_P). For n > 1, Eq. (20-12):
        E = [C/(n-1)] [1/X_P^(n-1) - 1/X_F^(n-1)]
    (Perry's printed Eq. 20-12 shows an obvious typesetting duplication of
    the exponents; the integration of Eq. 20-10 gives the form above.)
    For n = 2, Rittinger's law (energy proportional to new surface).

    Args:
        x_feed: feed particle size.
        x_product: product particle size (< x_feed).
        c: constant C in Perry's units.
        n: exponent (n = 1 Kick, n = 1.5 Bond, n = 2 Rittinger).

    Returns:
        Energy E in the units fixed by C and the sizes.
    """
    if x_product <= 0 or x_feed <= 0:
        raise ValueError("sizes must be positive")
    if x_product > x_feed:
        raise ValueError("product size must not exceed feed size")
    if n == 1:
        import math
        return c * math.log(x_feed / x_product)  # Kick, Eq. (20-11)
    return (c / (n - 1.0)) * (x_product ** (1.0 - n) - x_feed ** (1.0 - n))


def kick_energy(x_feed, x_product, c):
    """Kick's law, Perry Eq. (20-11), p. 20-13: E = C log(X_F/X_P)."""
    import math
    if x_product <= 0 or x_feed <= 0:
        raise ValueError("sizes must be positive")
    return c * math.log(x_feed / x_product)


def bond_energy(x_feed_um, x_product_um, work_index_kwh_per_ton):
    """Bond's law, Perry Eq. (20-13), p. 20-13.

        E = 10 Ei (1/sqrt(X_P) - 1/sqrt(X_F))
    with sizes X_F, X_P in micrometers (80 percent passing sizes) and Ei
    the Bond work index in kWh/ton (from Table 20-4, p. 20-14). Perry:
    "Extensive data on the work index have made this law useful for rough
    mill sizing."

    NOTE: the 7th-edition scan reads "E = 100 Ei(...)" where the standard
    Bond constant (Bond, Trans. AIME 193, 484 (1952), cited by Perry; also
    printed in later Perry editions) is 10. The digit string "1 0 0" in
    the OCR is ambiguous and the factor 100 gives unphysical energies
    (e.g. >100 kWh/t for limestone at ordinary duties); the standard
    factor 10 is implemented and the ambiguity is flagged here.

    Validity corrections printed by Perry (p. 20-13):
      - dry grinding: multiply Ei by 1.34 over wet grinding;
      - open circuit: multiply by another 1.34 over closed circuit;
      - product below 70 um: additional factor (10.3 + X_P)/(1.145 X_P).

    Args:
        x_feed_um: 80% passing feed size, micrometers.
        x_product_um: 80% passing product size, micrometers.
        work_index_kwh_per_ton: Bond work index Ei, kWh/ton.

    Returns:
        Specific energy E, kWh/ton.
    """
    if x_feed_um <= 0 or x_product_um <= 0:
        raise ValueError("sizes must be positive")
    return 10.0 * work_index_kwh_per_ton * (1.0 / x_product_um ** 0.5
                                            - 1.0 / x_feed_um ** 0.5)


def bond_corrections(ei, dry_grinding=True, open_circuit=True, x_product_um=None):
    """Apply Perry's work-index correction factors (p. 20-13).

    Rules of thumb printed by Perry: dry grinding increases the index by
    a factor of 1.34 over wet; open-circuit operations need another
    factor of 1.34 over closed circuit; for product size extrapolated
    below 70 um an additional correction factor (10.3 + X_P)/(1.145 X_P)
    applies (X_P in micrometers).

    Args:
        ei: measured work index, kWh/ton.
        dry_grinding: True if grinding dry.
        open_circuit: True if the mill operates open circuit.
        x_product_um: product size in micrometers, required if below 70.

    Returns:
        Corrected work index, kWh/ton.
    """
    ei_corr = ei * (1.34 if dry_grinding else 1.0) * (1.34 if open_circuit else 1.0)
    if x_product_um is not None and x_product_um < 70.0:
        ei_corr *= (10.3 + x_product_um) / (1.145 * x_product_um)
    return ei_corr


def work_index_from_crushing_resistance(impact_resistance, specific_gravity):
    """Work index estimate for jaw/gyratory crushers, Perry Eq. (20-14).

        Ei = 2.59 C_i / rho_i
    where C_i is the impact crushing resistance, (ft-lb)/in of thickness
    required to break, and rho_i the specific gravity. Ei is expressed in
    kWh/ton (Perry p. 20-13).

    Args:
        impact_resistance: C_i, (ft-lb)/in.
        specific_gravity: rho_i, dimensionless.

    Returns:
        Estimated work index Ei, kWh/ton.
    """
    if specific_gravity <= 0:
        raise ValueError("specific gravity must be positive")
    return 2.59 * impact_resistance / specific_gravity


# Table 20-4, Perry p. 20-14: average Bond work indices (Allis-Chalmers),
# kWh/ton (short ton). Reproduced from the printed table; the table spans
# 2088 tests. Perry's caution applies: "individual variations between
# materials in any classification may be quite large."
WORK_INDEX_TABLE = {
    "all materials tested": 13.81, "andesite": 22.13, "barite": 6.24,
    "basalt": 20.41, "bauxite": 9.45, "cement clinker": 13.49,
    "cement raw material": 10.57, "chrome ore": 9.60, "clay": 7.10,
    "clay, calcined": 1.43, "coal": 11.37, "coke": 20.70,
    "coke, fluid petroleum": 38.60, "coke, petroleum": 73.80,
    "copper ore": 13.13, "coral": 10.16, "diorite": 19.40,
    "dolomite": 11.31, "emery": 58.18, "feldspar": 11.67,
    "ferrochrome": 8.87, "ferromanganese": 7.77, "ferrosilicon": 12.83,
    "flint": 26.16, "fluorspar": 9.76, "gabbro": 18.45, "galena": 10.19,
    "garnet": 12.37, "glass": 3.08, "gneiss": 20.13, "gold ore": 14.83,
    "granite": 14.39, "graphite": 45.03, "gravel": 25.17,
    "gypsum rock": 8.16, "illite": 13.11, "iron ore": 15.44,
    "hematite": 12.68, "hematite-specular": 15.40,
    "limonite": 8.45, "magnetite": 10.21, "taconite": 14.87,
    "kyanite": 18.87, "lead ore": 11.40, "lead-zinc ore": 11.35,
    "limestone": 11.61, "limestone for cement": 10.18,
    "manganese ore": 12.46, "magnesite, dead burned": 16.80,
    "mica": 134.50, "molybdenum": 12.97, "nickel ore": 11.88,
    "oil shale": 18.10, "phosphate fertilizer": 13.03,
    "phosphate rock": 10.13, "potash ore": 8.88, "potash salt": 8.23,
    "pumice": 11.93, "pyrite ore": 8.90, "pyrrhotite ore": 9.57,
    "quartzite": 12.18, "quartz": 12.77, "rutile ore": 12.12,
    "sandstone": 11.53, "shale": 16.40, "silica": 13.53,
    "silica sand": 16.46, "silicon carbide": 26.17, "silver ore": 17.30,
    "sinter": 8.77, "slag": 15.76, "slag, iron blast furnace": 12.16,
    "slate": 13.83, "sodium silicate": 13.00, "spodumene ore": 13.70,
    "syenite": 14.90, "tile": 15.53, "tin ore": 10.81,
    "titanium ore": 11.88, "trap rock": 21.10, "uranium ore": 17.93,
    "zinc ore": 12.42,
}


def lookup_work_index(material):
    """Return the average Bond work index (kWh/ton) from Perry Table 20-4.

    Args:
        material: material name (lowercase; see WORK_INDEX_TABLE keys).

    Returns:
        Work index Ei, kWh/ton.

    Raises:
        KeyError: material not in the printed table. Perry's caution:
        "Caution should be used in applying the average work index values
        listed here to specific installations, since individual variations
        between materials in any classification may be quite large."
    """
    key = material.strip().lower()
    if key not in WORK_INDEX_TABLE:
        raise KeyError(f"material {material!r} not in Perry Table 20-4; "
                       "measure the work index or pick the closest class")
    return WORK_INDEX_TABLE[key]
