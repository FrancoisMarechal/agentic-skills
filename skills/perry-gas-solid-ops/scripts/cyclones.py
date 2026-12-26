"""Gas-solid separation equipment: gravity settlers and cyclones.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 17,
"Gas-Solid Separations" (James B. Dunson), pp. 17-19 to 17-55.

Chart-based design information that was NOT digitized (must be read from
the handbook figures and passed in as arguments):
  - Fig. 17-38: number of spirals Ns vs maximum cyclone velocity.
  - Fig. 17-39: single-particle collection-efficiency curve (grade curve).
  - Figs. 17-40/17-41: effect of inlet loading on collection efficiency.
"""

G = 9.80665  # m/s^2


def settling_chamber_efficiency(ut, length, height, v_gas=None, q=None, width=None):
    """Gravity settling chamber collection efficiency (Perry Eq. 17-1, p. 17-26).

    eta = u_t L / (H V) = u_t B L / q        (for eta <= 1.0)

    where u_t = particle settling velocity, L = chamber length, H = chamber
    height, V = average gas velocity, B = chamber width, q = volumetric gas
    flow rate. Perry (p. 17-27): efficiency depends on the total plan cross
    section and is independent of height; the gas velocity in the chamber
    should not exceed about 3 m/s to avoid reentrainment.

    Args:
        ut: particle settling velocity, m/s (Stokes or measured).
        length: chamber length L, m.
        height: chamber height H, m.
        v_gas: average gas velocity V, m/s (provide this OR q and width).
        q: volumetric gas flow rate, m^3/s.
        width: chamber width B, m.

    Returns:
        Collection efficiency, capped at 1.0 per Perry.
    """
    if v_gas is None:
        if q is None or width is None:
            raise ValueError("provide v_gas, or both q and width")
        v_gas = q / (width * height)
        return min(1.0, ut * width * length / q)
    return min(1.0, ut * length / (height * v_gas))


def minimum_collected_diameter(mu, q, width, length, rhop, rhog):
    """Smallest particle completely separated in a settling chamber (Eq. 17-2).

    Perry Eq. (17-2), p. 17-27:
        D_p,min = sqrt(18 mu H V / (g L (rho_p - rho)))
                = sqrt(18 mu q / (g B L (rho_p - rho)))
    assuming Stokes' law settling. (The printed equation carries a g_c
    conversion factor for US customary units; in SI it is simply g.)

    Args:
        mu: gas viscosity, Pa.s.
        q: volumetric gas flow rate, m^3/s.
        width: chamber width B, m.
        length: chamber length L, m.
        rhop: particle density, kg/m^3.
        rhog: gas density, kg/m^3.

    Returns:
        Minimum collected particle diameter, m.
    """
    return (18.0 * mu * q / (G * width * length * (rhop - rhog))) ** 0.5


def cyclone_cut_diameter(mu, bc, ns, vmax, rhop, rhog):
    """Theoretical particle size removed by a cyclone (Perry p. 17-28).

    Perry Sec. 17, p. 17-28 (Cyclone Efficiency, method of Zenz / PSRI):
        D_ph = sqrt(9 mu_a B_c / (pi N_s v_max (rho_p - rho_a)))
    "When consistent units are used, the particle size will either be in
    meters or feet. ... In practice, a design curve as given in Fig. 17-39
    uses D_ph as the size at which 50 percent of solids of a given size
    are collected by the cyclone."

    N_s (number of spirals) comes from Fig. 17-38 (NOT digitized here) as
    a function of the larger of inlet or outlet velocity; the total
    collection efficiency is the sum over size cuts of the grade
    efficiencies from Fig. 17-39.

    Args:
        mu: gas viscosity, Pa.s.
        bc: cyclone inlet width B_c, m.
        ns: number of gas spirals N_s (from Fig. 17-38 or measurement).
        vmax: maximum gas velocity (larger of inlet/outlet), m/s.
        rhop: particle density, kg/m^3.
        rhog: gas density, kg/m^3.

    Returns:
        D_ph, the theoretical (approximately 50% cut) particle size, m.
    """
    if ns <= 0 or vmax <= 0:
        raise ValueError("ns and vmax must be positive")
    return (9.0 * mu * bc / (3.141592653589793 * ns * vmax * (rhop - rhog))) ** 0.5


def _k_factor(area_ratio):
    """Contraction coefficient K vs area ratio, Perry Table 17-3, p. 17-28.

    Printed pairs: (0, 0.50), (0.1, 0.47), (0.2, 0.43), (0.3, 0.395),
    (0.4, 0.35). Linearly interpolated between printed points.
    """
    table = [(0.0, 0.50), (0.1, 0.47), (0.2, 0.43), (0.3, 0.395), (0.4, 0.35)]
    if area_ratio < 0 or area_ratio > 0.4:
        raise ValueError("area ratio outside Table 17-3 range (0 to 0.4)")
    for (r0, k0), (r1, k1) in zip(table, table[1:]):
        if r0 <= area_ratio <= r1:
            f = (area_ratio - r0) / (r1 - r0)
            return k0 + f * (k1 - k0)
    return table[-1][1]


def cyclone_pressure_drop(rhog, vm, a_in, a_out, f_friction=0.005, ds=None,
                          ns=None, din=None, loading=0.0, vm_vessel=0.0,
                          vp_in=None, vp_vessel=None, v_exit=None, vc=None,
                          inside_vessel=True):
    """Total cyclone pressure drop by the five-loss method (Perry pp. 17-28/29).

    Perry Sec. 17, "Pressure Drop", pp. 17-28 to 17-29 (Zenz/PSRI method):
      1. Inlet contraction:  dP = 0.5 rho (vm^2 - v_vessel^2 + K vm^2)
         (K from Table 17-3 vs area ratio; omit for external cyclones where
         the dP tap measures the acceleration - Perry).
      2. Particle acceleration: dP = L vm (vp_in - vp_vessel); for small
         particles vp = gas velocity, so dP = L vm^2, with L the solids
         loading, kg/m^3.
      3. Barrel friction: dP = 2 f rho vm^2 pi D_s N_s / d_in, with
         d_in = 4 x (inlet area)/(inlet perimeter) and f based on the
         Reynolds number on the inlet area.
      4. Gas flow reversal: dP = rho v_cu^2 / 2 (v_cu = velocity in the
         cyclone barrel).
      5. Exit contraction: dP = 0.5 rho (v_out^2 - v_c^2 + K v_out^2),
         K from Table 17-3 on the barrel/exit-tube area ratio.
    "The total pressure drop is the sum of the 5 individual pressure drops."
    Perry warns (p. 17-29) that the *observed* pressure drop is a strong
    function of solids loading and can be ~2.5x the calculated value when
    solids are absent (Fig. 17-42, not digitized).

    Args:
        rhog: gas density, kg/m^3.
        vm: maximum gas velocity (inlet), m/s.
        a_in: inlet duct area, m^2.
        a_out: outlet (exit tube) area, m^2.
        f_friction: Darcy-type friction factor f (dimensionless).
        ds: cyclone barrel diameter D_s, m (needed for loss 3).
        ns: number of spirals N_s (needed for loss 3).
        din: equivalent inlet diameter d_in, m (4 x area/perimeter);
             computed from a_in as a circular equivalent if not given.
        loading: solids loading L, kg/m^3 (loss 2; 0 for clean gas).
        vm_vessel: vessel velocity v_vessel, m/s (loss 1).
        vp_in, vp_vessel: particle velocities (default: equal to gas).
        v_exit: exit tube velocity v_out, m/s (loss 5).
        vc: barrel velocity v_c, m/s (losses 4 and 5).
        inside_vessel: False to omit the inlet-contraction loss for an
            externally connected cyclone (Perry's own caveat).

    Returns:
        dict with individual losses and 'total' in Pa.
    """
    losses = {}
    # 1. inlet contraction
    if inside_vessel:
        k_in = _k_factor(1.0 - a_in / a_out) if a_out > 0 else 0.5
        # area ratio: (vessel-to-inlet) contraction; K vs area ratio of the
        # larger upstream to smaller downstream area, per Table 17-3.
        area_ratio = a_in / a_out if a_out > 0 else 0.0
        k_in = _k_factor(area_ratio) if area_ratio <= 0.4 else 0.5
        losses["inlet_contraction"] = 0.5 * rhog * (vm ** 2 - vm_vessel ** 2 + k_in * vm ** 2)
    else:
        losses["inlet_contraction"] = 0.0
    # 2. particle acceleration
    vp_in = vp_in if vp_in is not None else vm
    vp_vessel = vp_vessel if vp_vessel is not None else vm_vessel
    losses["particle_acceleration"] = loading * vm * (vp_in - vp_vessel)
    # 3. barrel friction
    if ds is not None and ns is not None:
        d_in = din if din is not None else (4.0 * a_in / (2.0 * (a_in ** 0.5 * 3.544)))
        losses["barrel_friction"] = 2.0 * f_friction * rhog * vm ** 2 * 3.141592653589793 * ds * ns / d_in
    else:
        losses["barrel_friction"] = 0.0
    # 4. gas flow reversal
    losses["flow_reversal"] = rhog * (vc ** 2) / 2.0 if vc is not None else 0.0
    # 5. exit contraction
    if v_exit is not None and vc is not None:
        area_ratio = (ds ** 2) / ((4.0 * a_out / 3.141592653589793)) if (a_out > 0 and ds) else 0.0
        k_ex = _k_factor(min(area_ratio, 0.4)) if area_ratio > 0 else 0.5
        losses["exit_contraction"] = 0.5 * rhog * (v_exit ** 2 - vc ** 2 + k_ex * v_exit ** 2)
    else:
        losses["exit_contraction"] = 0.0
    losses["total"] = sum(losses.values())
    return losses
