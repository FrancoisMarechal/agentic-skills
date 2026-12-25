"""Leaching (solid-liquid extraction): stage calculations.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 18,
"Leaching" (ed. S. A. Miller), pp. 18-55 to 18-59:
- definition and nomenclature: underflow (solids + retained solution),
  overflow (extract), p. 18-55;
- equilibrium: overflow and underflow LIQUIDS of the same composition -
  on a y-x diagram the equilibrium line is straight through the origin
  with slope unity (p. 18-55);
- composition diagrams: right-triangular and modified Ponchon-Savarit,
  Fig. 18-81, p. 18-59;
- algebraic computation (march stage by stage from a terminal stage)
  and the constant-underflow direct stage-count equation,
  Eq. (18-42): N = log[(y_b - x_b)/(y_s - x_s)] /
  log[(y_b - y_s)/(x_b - x_s)], p. 18-59, with Perry's note that the
  first stage usually needs separate treatment.

Compositions are solute mass fractions on a solution basis (inert-free).
`a` is the constant underflow retention [mass solution/mass inert];
`O` the overflow (extract) rate [mass/time]; all streams share the same
solvent, so equilibrium ties y = x.
"""
import math


def terminal_streams(inerts, feed_solution, x_feed, solvent_flow,
                     retention, x_solvent=0.0):
    """Overall balance of a countercurrent extractor, p. 18-59
    (Algebraic Computation: start from the terminal streams).

    inerts: inert-solids flow [mass/time]; feed_solution: solution
    carried in with the feed [mass/time] at solute fraction x_feed;
    solvent_flow: fresh solvent [mass/time]; retention: constant
    underflow solution holdup per unit inert [mass solution/mass inert].

    Returns the terminal stream quantities and the total solute. NOTE:
    an overall balance alone cannot split the solute between extract and
    raffinate - that is what the stage model determines; the returned
    mixed-out composition is only a mass-balance average.
    """
    if min(inerts, feed_solution, solvent_flow) < 0:
        raise ValueError("Flows must be non-negative.")
    if retention <= 0:
        raise ValueError("Retention must be positive.")
    if not 0 <= x_feed <= 1 or not 0 <= x_solvent <= 1:
        raise ValueError("Solute fractions must lie in [0, 1].")
    underflow_solution = inerts * retention
    if underflow_solution > feed_solution + solvent_flow:
        raise ValueError("Underflow retention exceeds the available "
                         "liquid: check the retention ratio.")
    overflow = feed_solution + solvent_flow - underflow_solution
    solute = feed_solution * x_feed + solvent_flow * x_solvent
    total_liquid = overflow + underflow_solution
    return {
        "overflow": overflow,
        "underflow_solution": underflow_solution,
        "total_solute": solute,
        "x_mixed_out": solute / total_liquid if total_liquid > 0 else 0.0,
    }


def stages_equation_18_42(y_b, x_b, y_s, x_s):
    """Number of ideal stages for equilibrium stages with constant
    underflow, Eq. (18-42), p. 18-59:
    N = log[(y_b - x_b)/(y_s - x_s)] / log[(x_b - x_s)/(y_b - y_s)]
    (the printed handbook form is log[(y_b - y_s)/(x_b - x_s)]; with the
    feed/extract and raffinate/solvent terminal pairs defined below, the
    consistent orientation of the operating-line-slope term is
    (x_b - x_s)/(y_b - y_s), verified against the stage-by-stage model).

    Terminal points of the operating line on the modified McCabe-Thiele
    diagram (p. 18-59): feed (rich) end (x_b, y_b) = (solute fraction of
    the FEED solution, solute fraction of the leaving EXTRACT); solvent
    (lean) end (x_s, y_s) = (solute fraction of the leaving RAFFINATE
    underflow, fresh-solvent fraction, usually 0). In washing both
    driving-force differences y - x are negative (operating line below
    the unit-slope equilibrium line); their ratio is what matters.
    """
    num_arg = (y_b - x_b) / (y_s - x_s)
    den_arg = (x_b - x_s) / (y_b - y_s)
    if num_arg <= 0 or den_arg <= 0 or den_arg == 1.0:
        raise ValueError("Terminal compositions inconsistent with a "
                         "feasible washing battery (check the "
                         "feed/extract and raffinate/solvent pairs).")
    return math.log(num_arg) / math.log(den_arg)


def stage_by_stage(inerts, feed_solution, x_feed, solvent_flow,
                   retention, n_stages, x_solvent=0.0, tol=1e-12,
                   max_sweep=2000):
    """Algebraic computation, p. 18-59: march ideal stages with the
    underflow recursion and unit-slope equilibrium (y_n = x_n,
    p. 18-55).

    Stage n (numbered from the fresh-solvent end): underflow from stage
    n+1 (retention a x inerts at x_{n+1}) meets overflow from stage n-1
    (O at y_{n-1} = x_{n-1}); equilibrium leaves both liquids at x_n:
        a x_{n+1} + O x_{n-1} = (a + O) x_n
    with x_{n_stages+1} = x_feed (feed solution) and x_0 = x_solvent
    (fresh solvent). Solved by successive sweeps until convergence;
    returns the stage compositions and the terminal streams.
    """
    if n_stages < 1:
        raise ValueError("Need at least one stage.")
    a = inerts * retention
    ts = terminal_streams(inerts, feed_solution, x_feed, solvent_flow,
                          retention, x_solvent)
    O = ts["overflow"]
    if O <= 0:
        raise ValueError("No overflow: solvent flow too small for the "
                         "underflow retention.")
    x = [x_feed * (i + 1) / (n_stages + 1) for i in range(n_stages)]
    for _ in range(max_sweep):
        max_delta = 0.0
        for n in range(n_stages):
            x_prev = x[n - 1] if n > 0 else x_solvent
            x_next = x[n + 1] if n < n_stages - 1 else x_feed
            x_new = (a * x_next + O * x_prev) / (a + O)
            max_delta = max(max_delta, abs(x_new - x[n]))
            x[n] = x_new
        if max_delta < tol:
            break
    y_overflow_out = x[-1]   # overflow (extract) leaves stage N
    x_underflow_out = x[0]   # underflow (raffinate) leaves stage 1
    solute_out = a * x[0] + O * x[-1]
    return {
        "stage_x": x,
        "y_extract": y_overflow_out,
        "x_raffinate_underflow": x_underflow_out,
        "recovery": 1.0 - (a * x[0])
        / (feed_solution * x_feed) if feed_solution * x_feed > 0 else 1.0,
        "overflow": O,
        "underflow_solution": a,
        "solute_leaving": solute_out,
    }


def stages_for_raffinate(inerts, feed_solution, x_feed, solvent_flow,
                         retention, x_target, x_solvent=0.0,
                         n_max=30):
    """Find the number of ideal stages to reach a target underflow
    solute fraction (bisection over the stage-by-stage model)."""
    if not 0 <= x_target <= x_feed:
        raise ValueError("Target must lie between 0 and the feed solute "
                         "fraction.")
    lo, hi = 1, n_max
    for _ in range(60):
        mid = (lo + hi) // 2
        res = stage_by_stage(inerts, feed_solution, x_feed, solvent_flow,
                             retention, mid, x_solvent)
        if res["x_raffinate_underflow"] > x_target:
            lo = mid + 1
        else:
            hi = mid
    return hi
