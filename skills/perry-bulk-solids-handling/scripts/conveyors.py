"""Screw-conveyor capacity and power from the printed Perry tables.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 21,
"Handling of Bulk Solids and Packaging of Solids and Liquids"
(Grantges J. Raymus), "Screw Conveyors", pp. 21-5 to 21-9.

Perry states (p. 21-7): "Power calculations for screw conveyors are well
standardized. However, each manufacturer has grouped numerical constants
in a different fashion..." - the printed data are therefore tables, which
are digitized here exactly as printed, with interpolation for preliminary
estimates (Perry: "values ... can be interpolated for preliminary
estimates and designs").

Sources:
  - Table 21-5 (p. 21-7): capacity per rpm vs screw diameter for three
    loading classes (45, 30 and 15 percent of cross-section occupied).
  - Table 21-6 (p. 21-8): Fairfield Engineering data for a 50 lb/ft3
    material: capacities, speeds and motor horsepower vs conveyor length.
"""

# Table 21-5 (Perry p. 21-7), FMC Corporation data.
# Capacity at 1 rpm and capacity at the maximum-economical rpm, ft3/h,
# for horizontal screw conveyors at three trough loadings.
# _SCREW_CAPACITY[loading_pct][diameter_in] = (cap_at_1rpm, cap_at_max_rpm)
# The maximum rpm is implied by the printed pair (max_cap / cap_1rpm); it
# is not always a round number (e.g. 20-in at 45%: 10000/95 = 105.3 rpm).
_SCREW_CAPACITY = {
    45: {6: (2.27, 375.0), 9: (8.0, 1200.0), 12: (19.3, 2700.0),
         14: (30.8, 4000.0), 16: (46.6, 5600.0), 18: (66.1, 7600.0),
         20: (95.0, 10000.0)},
    30: {6: (1.5, 75.0), 9: (5.6, 280.0), 12: (13.3, 665.0),
         14: (21.1, 1055.0), 16: (31.4, 1570.0), 18: (45.4, 2270.0),
         20: (62.1, 3105.0)},
    15: {6: (0.75, 25.0), 9: (2.8, 90.0), 12: (6.7, 200.0),
         14: (10.5, 300.0), 16: (15.7, 425.0), 18: (22.7, 590.0),
         20: (31.1, 780.0)},
}

# Table 21-6 (Perry p. 21-8), Fairfield Engineering Co. data for
# 50 lb/ft3 material, pipe-mounted sectional spiral flights.
# Rows: (tons/h, ft3/h, flight diam in, rpm, hp at motor for 15/30/45/60/75 ft)
_SCREW_POWER_ROWS = [
    (5, 200, 9, 40, 0.43, 0.85, 1.27, 1.69, 2.11),
    (10, 400, 10, 55, 0.85, 1.69, 2.25, 3.00, 3.75),
    (15, 600, 10, 80, 1.27, 2.25, 3.38, 3.94, 4.93),
    (15, 600, 12, 45, 1.27, 2.25, 3.38, 3.94, 4.93),
    (20, 800, 12, 60, 1.69, 3.00, 3.94, 4.87, 5.63),
    (25, 1000, 12, 75, 2.12, 3.75, 4.93, 5.63, 6.55),
    (25, 1000, 14, 45, 2.12, 3.75, 4.93, 5.63, 6.55),
    (30, 1200, 14, 55, 2.25, 3.94, 5.05, 6.75, 7.50),
    (35, 1400, 14, 65, 2.62, 4.58, 5.90, 7.00, 8.75),
    (40, 1600, 16, 50, 3.00, 4.50, 6.75, 8.00, 10.00),
]
_SCREW_POWER_LENGTHS_FT = [15, 30, 45, 60, 75]


def screw_capacity(diameter_in, rpm, loading_pct):
    """Screw-conveyor volumetric capacity from Perry Table 21-5 (p. 21-7).

    Capacity at 1 rpm scales linearly with rotational speed over the
    economical range (Table 21-5 lists the capacity both "at 1 rpm" and
    "at max rpm" - a linear scaling by construction of the printed table).

    Args:
        diameter_in: screw diameter, in (6, 9, 12, 14, 16, 18, 20).
        rpm: rotational speed, rev/min (clamped to the printed max rpm).
        loading_pct: trough loading class: 45 (free-flowing, Classes
            A,B,C,D,H 16/26/36), 30 (17/27/37) or 15 (18/28/38) percent of
            cross-section occupied, per Table 21-5 material classes.

    Returns:
        dict with capacity in ft3/h (and m3/h), the printed max rpm and
        the approximate area occupied fraction.
    """
    if loading_pct not in _SCREW_CAPACITY:
        raise ValueError("loading_pct must be 45, 30 or 15 (Table 21-5 classes)")
    table = _SCREW_CAPACITY[loading_pct]
    if diameter_in not in table:
        raise ValueError(f"diameter {diameter_in} in not in Table 21-5 "
                         f"(available: {sorted(table)})")
    cap_1rpm, cap_max = table[diameter_in]
    max_rpm = cap_max / cap_1rpm
    rpm_eff = min(rpm, max_rpm)
    cap = cap_1rpm * rpm_eff
    return {"capacity_ft3h": cap, "capacity_m3h": cap * 0.02832,
            "rpm_used": rpm_eff, "max_rpm": max_rpm,
            "capacity_at_max_rpm_ft3h": cap_max,
            "area_occupied_pct": loading_pct}


def screw_motor_hp(tons_per_h, length_ft):
    """Approximate screw-conveyor motor size from Perry Table 21-6 (p. 21-8).

    Fairfield Engineering data for a 50 lb/ft3 material of average
    conveyability, pipe-mounted sectional spiral flights; capacities
    based on screws carrying 31 percent of their cross section. Perry:
    "Horsepowers listed are calculated for average conditions and are of
    the proper motor size with factors for length of conveyor, momentary
    overloads, etc., taken into consideration."

    The nearest tabulated capacity row is selected and the motor hp is
    linearly interpolated between the two bracketing conveyor lengths.

    Args:
        tons_per_h: capacity, short tons/h (2000 lb).
        length_ft: conveyor length, ft (15 to 75).

    Returns:
        dict with the tabulated duty (capacity, diameter, rpm) and the
        interpolated motor hp.
    """
    if not 15 <= length_ft <= 75:
        raise ValueError("Table 21-6 covers 15 to 75 ft conveyor lengths")
    best = min(_SCREW_POWER_ROWS, key=lambda r: abs(r[0] - tons_per_h))
    tons, ft3h, diam, rpm = best[0], best[1], best[2], best[3]
    hps = best[4:9]
    if length_ft <= _SCREW_POWER_LENGTHS_FT[0]:
        hp = hps[0]
    elif length_ft >= _SCREW_POWER_LENGTHS_FT[-1]:
        hp = hps[-1]
    else:
        for i in range(len(_SCREW_POWER_LENGTHS_FT) - 1):
            l0, l1 = _SCREW_POWER_LENGTHS_FT[i], _SCREW_POWER_LENGTHS_FT[i + 1]
            if l0 <= length_ft <= l1:
                f = (length_ft - l0) / (l1 - l0)
                hp = hps[i] + f * (hps[i + 1] - hps[i])
                break
    return {"tabulated_tons_per_h": tons, "capacity_ft3h": ft3h,
            "flight_diameter_in": diam, "rpm": rpm, "motor_hp": hp}


def belt_lump_size_limit(belt_width_in, fines_fraction=None):
    """Maximum lump size on a belt conveyor, from Perry p. 21-8 rules.

    Perry (p. 21-8): "For a 600-mm (24-in) belt, uniform lump size can
    range up to about 102 mm (4 in). For each 152-mm (6-in) increase in
    belt width, lump size can increase by about 51 mm (2 in). If material
    contains around 90 percent fines, lump size can be increased by
    around 50 percent."

    Args:
        belt_width_in: belt width, in.
        fines_fraction: fraction of fines in the material; if >= 0.9 the
            lump size may be increased by 50 percent.

    Returns:
        Maximum lump size, in.
    """
    lump = 4.0 + 2.0 * round((belt_width_in - 24.0) / 6.0)
    if fines_fraction is not None and fines_fraction >= 0.9:
        lump *= 1.5
    return lump
