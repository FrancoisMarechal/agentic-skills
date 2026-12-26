"""Water properties from the printed Perry tables.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 2
"Physical and Chemical Data" (P. E. Liley et al.), pp. 2-48/49 and 2-91/92.

GENERIC SKILL: a data-access module serving every other skill that needs
water properties (psychrometry, evaporation, heat exchange, sampling,
drying). Only tables printed in Perry Sec. 2 are digitized, exactly as
printed, at their printed precision (integer degrees Celsius); linear
interpolation between printed points is provided and flagged.

Digitized here:
  - Table 2-5 (p. 2-49): vapor pressure of liquid water, 0 to 100 C, mmHg.
  - Table 2-28 (pp. 2-91/92): density of water, 0 to 100 C, kg/m3.

NOT digitized (Sec. 2 is 374 pages of tables; the rest is routed to the
handbook or to the chemical-compound-properties skill): solubilities,
solution vapor pressures, critical constants (Table 2-164), latent heats,
heat capacities, thermodynamic property tables.
"""

# Table 2-5, Perry p. 2-49 (sources printed by Perry: Holborn, Scheel and
# Henning, Warmetabellen, 1909): vapor pressure of liquid water, mmHg.
# Integer degrees Celsius, exactly as printed.
VAPOR_PRESSURE_MMHG = {
    0: 4.579, 1: 4.926, 2: 5.294, 3: 5.685, 4: 6.101, 5: 6.543,
    6: 7.013, 7: 7.513, 8: 8.045, 9: 8.609, 10: 9.209, 11: 9.844,
    12: 10.518, 13: 11.231, 14: 11.987, 15: 12.788, 16: 13.634,
    17: 14.530, 18: 15.477, 19: 16.477, 20: 17.535, 21: 18.650,
    22: 19.827, 23: 21.068, 24: 22.377, 25: 23.756, 26: 25.209,
    27: 26.739, 28: 28.349, 29: 30.043, 30: 31.824, 31: 33.695,
    32: 35.663, 33: 37.729, 34: 39.898, 35: 42.175, 36: 44.563,
    37: 47.067, 38: 49.692, 39: 52.442, 40: 55.324, 41: 58.34,
    42: 61.50, 43: 64.80, 44: 68.26, 45: 71.88, 46: 75.65, 47: 79.60,
    48: 83.71, 49: 88.02, 50: 92.51, 51: 97.20, 52: 102.09,
    53: 107.20, 54: 112.51, 55: 118.04, 56: 123.80, 57: 129.82,
    58: 136.08, 59: 142.60, 60: 149.38, 61: 156.43, 62: 163.77,
    63: 171.38, 64: 179.31, 65: 187.54, 66: 196.09, 67: 204.96,
    68: 214.17, 69: 223.73, 70: 233.7, 71: 243.9, 72: 254.6,
    73: 265.7, 74: 277.2, 75: 289.1, 76: 301.4, 77: 314.1, 78: 327.3,
    79: 341.0, 80: 355.1, 81: 369.7, 82: 384.9, 83: 400.6, 84: 416.8,
    85: 433.6, 86: 450.9, 87: 468.7, 88: 487.1, 89: 506.1, 90: 525.76,
    91: 546.05, 92: 566.99, 93: 588.60, 94: 610.90, 95: 633.90,
    96: 657.62, 97: 682.07, 98: 707.27, 99: 733.24, 100: 760.00,
}

# Table 2-28, Perry pp. 2-91/92: density of water, kg/m3, integer C,
# exactly as printed (the .0 column of the printed table).
DENSITY_KG_M3 = {
    0: 999.839, 1: 999.898, 2: 999.940, 3: 999.964, 4: 999.972,
    5: 999.964, 6: 999.940, 7: 999.901, 8: 999.848, 9: 999.781,
    10: 999.699, 11: 999.605, 12: 999.497, 13: 999.377, 14: 999.244,
    15: 999.099, 16: 998.943, 17: 998.775, 18: 998.595, 19: 998.405,
    20: 998.204, 21: 997.992, 22: 997.770, 23: 997.538, 24: 997.296,
    25: 997.045, 26: 996.783, 27: 996.513, 28: 996.233, 29: 995.945,
    30: 995.647, 31: 995.341, 32: 995.026, 33: 994.703, 34: 994.371,
    35: 994.032, 36: 993.684, 37: 993.328, 38: 992.965, 39: 992.594,
    40: 992.215, 41: 991.830, 42: 991.436, 43: 991.036, 44: 990.628,
    45: 990.213, 46: 989.792, 47: 989.363, 48: 988.928, 49: 988.485,
    50: 988.037, 51: 987.581, 52: 987.120, 53: 986.652, 54: 986.177,
    55: 985.696, 56: 985.219, 57: 984.716, 58: 984.217, 59: 983.712,
    60: 983.200, 61: 982.683, 62: 982.160, 63: 981.631, 64: 981.097,
    65: 980.557, 66: 980.011, 67: 979.459, 68: 978.902, 69: 978.339,
    70: 977.771, 71: 977.198, 72: 976.619, 73: 976.035, 74: 975.445,
    75: 974.850, 76: 974.250, 77: 973.645, 78: 973.025, 79: 972.419,
    80: 971.799, 81: 971.173, 82: 970.543, 83: 969.907, 84: 969.267,
    85: 968.621, 86: 967.971, 87: 967.316, 88: 966.656, 89: 965.991,
    90: 965.321, 91: 964.647, 92: 963.967, 93: 963.284, 94: 962.595,
    95: 961.902, 96: 961.204, 97: 960.501, 98: 959.794, 99: 959.082,
    100: 958.365,
}


def _interp(table, t):
    """Linear interpolation between printed integer-C table values.

    NOTE: linear interpolation between printed points only; outside the
    printed range (0-100 C) an error is raised rather than extrapolated.
    """
    if not 0.0 <= t <= 100.0:
        raise ValueError("printed tables cover 0 to 100 C only; do not "
                         "extrapolate (Perry Sec. 2)")
    t0 = int(t)
    if t0 == 100:
        return table[100]
    t1 = t0 + 1
    f = t - t0
    return table[t0] + f * (table[t1] - table[t0])


def vapor_pressure(t_c):
    """Vapor pressure of liquid water, Perry Table 2-5 (p. 2-49).

    Validated on printed values: 4.579 mmHg at 0 C, 23.756 at 25 C,
    760.00 at 100 C.

    Args:
        t_c: temperature, C (0 to 100).

    Returns:
        Vapor pressure in mmHg (as printed by Perry; divide by 760 for
        atm, multiply by 133.322 for Pa).
    """
    return _interp(VAPOR_PRESSURE_MMHG, t_c)


def vapor_pressure_pa(t_c):
    """Vapor pressure of liquid water in Pa (Table 2-5 converted)."""
    return vapor_pressure(t_c) * 133.322


def density(t_c):
    """Density of water, Perry Table 2-28 (pp. 2-91/92).

    Validated on printed values: 999.839 kg/m3 at 0 C, maximum 999.972
    at 4 C, 998.204 at 20 C, 958.365 at 100 C.

    Args:
        t_c: temperature, C (0 to 100).

    Returns:
        Density in kg/m3.
    """
    return _interp(DENSITY_KG_M3, t_c)


def max_density_temperature():
    """The temperature of maximum density, 4 C (Table 2-28: 999.972 kg/m3).

    Returns 4.0 (the printed table's maximum, at the printed precision).
    """
    return 4.0
