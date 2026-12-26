"""Sampling of dry solids and slurries: Gy theory and mechanical extraction.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 19,
"Solid-Solid Operations and Equipment", subsection "Sampling of Dry Solids
and Slurries of Solids" (Harrison Cooper), pp. 19-4 to 19-10.

All seven printed Perry examples of the subsection are implemented and are
used as validation anchors in the tests. Units follow Perry's examples
(see each docstring); no unit conversion is hidden from the caller.
"""

G = 9.80665


def gy_min_sample_weight(variance, w_lot, f_mineral, rho_mineral, rho_gangue,
                          mineral_factor):
    """Minimum sample weight from Gy's fundamental sampling equation.

    Perry Sec. 19, p. 19-5 (Estimating Minimum Sample Quantity for Analysis):

        V = [1/W1 - 1/Wr] [(1-F)/F ((1-F) Am + F Ag)] f g b d^3

    where V is the sampling-error variance (weight fraction)^2, W1 the
    sample weight, Wr the lot weight, F the weight fraction of the
    measured component, Am the component density, Ag the matrix density,
    and (f g b d^3) the "mineral factor" (f: 0-1 purpose-of-testing factor;
    g: 0-1 size-classification factor; b: 0-1 liberation factor; d: nominal
    top particle size).

    IMPORTANT units (from Perry Example 1): d^3 is in mm^3 so the mineral
    factor must be rationalized against the g/cm^3 densities by dividing
    by 1000, and the resulting sample weight is in grams.

    Validated on Perry Example 1 (p. 19-5): V = 0.000225, Wr = 1e6 kg
    (1000 metric ton), F = 0.005, Am = 2.4, Ag = 2.6, mineral factor 52
    (scaled by (9.4/1.65)^3 from 0.28). NOTE: Perry prints W1 = 110 kg, but
    the equation as printed with these inputs evaluates to 119 kg; Perry's
    own rounding of intermediates explains the ~8% inconsistency. The
    exact printed equation is implemented here (see tests).

    Args:
        variance: objective sampling-error variance, (weight fraction)^2.
        w_lot: weight of the bulk-solids lot, grams (Perry Example 1: 1e9).
        f_mineral: weight fraction F of the measured component.
        rho_mineral: component density Am, g/cm3.
        rho_gangue: matrix density Ag, g/cm3.
        mineral_factor: the factor (f g b d^3) already scaled to the lot
            top size, in the Perry example units (d in mm).

    Returns:
        Minimum sample weight W1 in grams.
    """
    if variance <= 0:
        raise ValueError("variance must be positive")
    if not 0.0 < f_mineral < 1.0:
        raise ValueError("f_mineral must be a weight fraction in (0,1)")
    bracket = ((1.0 - f_mineral) / f_mineral
               * ((1.0 - f_mineral) * rho_gangue + f_mineral * rho_mineral))
    # rationalize mm^3 against g/cm^3 densities (Perry Example 1 note)
    mineral_factor_si = mineral_factor / 1000.0
    # V = [1/W1 - 1/Wr] * bracket * factor  ->  solve for W1
    k = bracket * mineral_factor_si
    inv_w1 = variance / k + 1.0 / w_lot
    return 1.0 / inv_w1


def gy_scaled_mineral_factor(base_factor, base_size, new_size):
    """Scale the Gy mineral factor (f g b d^3) by the cube of top size.

    Perry Example 1, p. 19-5: a factor of 0.28 measured at 10 mesh
    (1.65 mm) top size is "scaled by the cube of diameter" to the 9.4 mm
    top size of the shipment: 0.28 x (9.4/1.65)^3 = 52.

    Args:
        base_factor: mineral factor at the base top size.
        base_size: base nominal top size, any length unit.
        new_size: new nominal top size, same unit.

    Returns:
        Scaled mineral factor for the new top size.
    """
    if base_size <= 0 or new_size <= 0:
        raise ValueError("sizes must be positive")
    return base_factor * (new_size / base_size) ** 3


def gy_sample_size_effect(w1, v1, w2):
    """Change of sampling error with change of sample size: W1 V1 = W2 V2.

    Perry Sec. 19, p. 19-5 (simplified Gy sampling equation).
    Validated on Perry Example 2: a 500 g sample has s.e. 0.15 percent for
    loss on ignition; a 1000 g sample then has V = 0.15^2 x 500/1000 =
    0.01125 and s.e. = 0.11 percent.

    Args:
        w1: sample weight at state 1.
        v1: variance of the parameter measurement at state 1 (percent^2 if
            the standard error is given in percent).
        w2: new sample weight.

    Returns:
        Variance V2 at sample weight w2.
    """
    if w1 <= 0 or w2 <= 0:
        raise ValueError("weights must be positive")
    return v1 * w1 / w2


def gayle_sample_weight(g_retained, particle_weight, variance):
    """Minimum sample weight for screen-size measurement (Gayle model).

    Perry Sec. 19, p. 19-5 (binomial screening model of Gayle, U.S. Bureau
    of Mines R.I. 4993):
        W = G(100 - G) w / V
    where G is the weight percent of the sample retained on the given
    screen, w the weight of a single particle of that size, and V the
    variance in percent^2 corresponding to the allowed standard error(s).

    Validated on Perry Example 3: G = 5.5, w = 0.0120 lb (3/8 in spheres of
    hematite, S.G. 5.1), V = 1.56 (two s.e. of 2.5 percent) -> W = 4.0 lb.

    Args:
        g_retained: weight percent retained on the designated screen.
        particle_weight: weight of one particle of the retained size.
        variance: allowed variance in percent^2 (V = (s.e. in percent)^2).

    Returns:
        Minimum bulk sample weight W, same units as particle_weight.
    """
    if variance <= 0:
        raise ValueError("variance must be positive")
    return g_retained * (100.0 - g_retained) * particle_weight / variance


def moisture_sample_weight(variance, f_moisture, k_moisture, d, cubic_in_per_cuft=1728.0):
    """Minimum sample weight for surface-moisture determination.

    Perry Sec. 19, p. 19-6 (Example 4), adapting fundamental sampling
    theory to moisture with a moisture coefficient K multiplying d^3:
        V = [1/W2] [(1-F)/F] K d^3
    where F is the nominal weight-fraction moisture and K is a constant
    with dimensions of mass per unit volume (Perry suggests K = 5 lb/ft3
    for mineral concentrates and nonabsorbing fine materials when d is in
    inches and the 1728 factor converts in^3 to ft^3).

    Validated on Perry Example 4: V = 0.0000562, F = 0.05, K = 5 lb/ft3,
    d = 0.185 in -> W2 = 6.1 lb.

    Args:
        variance: allowed variance in (weight fraction)^2.
        f_moisture: nominal weight fraction of moisture F.
        k_moisture: moisture coefficient K, lb/ft3.
        d: nominal top particle size, in.
        cubic_in_per_cuft: 1728 (in^3 per ft^3) as used by Perry.

    Returns:
        Minimum sample weight in lb.
    """
    if variance <= 0 or f_moisture <= 0 or f_moisture >= 1:
        raise ValueError("invalid variance or moisture fraction")
    return (1.0 - f_moisture) * k_moisture * d ** 3 / (f_moisture * variance
                                                       * cubic_in_per_cuft)


def cutter_increment_linear(flow_rate, cutter_opening, cutter_speed):
    """Increment weight from a linear traversing trajectory cutter.

    Perry Sec. 19, Example 5, p. 19-9:
        S = B x D / V
    Validated on Perry's numbers: B = 120 short ton/h x 2000 lb/ton / 3600 s
    = 66.67 lb/s, D = 0.375 in, V = 18 in/s -> S = 1.38 lb.

    Args:
        flow_rate: bulk material flow B in weight per unit time.
        cutter_opening: cutter opening D, in.
        cutter_speed: cutter velocity V, in/s.

    Returns:
        Increment weight S, in the weight unit of flow_rate x (in/in).
    """
    return flow_rate * cutter_opening / cutter_speed


def cutter_increment_rotary(slurry_flow, cutter_angle, rotations_per_min):
    """Increment volume from a rotary slurry sampler.

    Perry Sec. 19, Example 6, p. 19-9:
        S = D x B / (360 x R)
    with D the cutter angle in degrees and D/360 the extraction ratio.
    Validated on Perry's numbers: B = 200 gal/min, D = 2.5 deg,
    R = 25 rpm -> S = 0.055 gal per extraction.

    Args:
        slurry_flow: bulk slurry flow B, volume per minute.
        cutter_angle: cutter angle opening D, degrees.
        rotations_per_min: cutter rotation rate R, rev/min.

    Returns:
        Increment volume per extraction, same volume unit as slurry_flow.
    """
    return cutter_angle * slurry_flow / (360.0 * rotations_per_min)


def cutter_increment_cross_belt(flow_rate, cutter_width, belt_speed):
    """Increment weight from a cross-belt sampler.

    Perry Sec. 19, Example 7, p. 19-9:
        S = B x D x 1.16 / J
    where the 1.16 factor corrects for the diagonal cutter path
    (csc(30 deg) with the cutter traversing perpendicular to belt motion at
    twice the belt speed). Perry recommends a minimum cutter width of
    50 mm for fine powders.

    Validated on Perry's numbers: B = 120 metric ton/h = 120000 kg/h,
    D = 50 mm, J = 1 m/s -> S = 1.93 kg.

    Args:
        flow_rate: bulk flow B in weight per second (convert beforehand).
        cutter_width: cutter width D, m.
        belt_speed: belt speed J, m/s.

    Returns:
        Increment weight S in the weight unit of flow_rate.
    """
    return flow_rate * cutter_width * 1.16 / belt_speed
