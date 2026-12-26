"""Batch and continuous mill simulation by the population balance.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 20,
"Simulation of Milling Circuits" (pp. 20-18 to 20-21), Eqs. (20-19)
to (20-29), plus the classifier selectivity and recycle relations.

No printed numeric example exists in the handbook for the batch grinding
equations; validation is by cross-validation (Euler/matrix method vs the
Reid analytical solution) and by mass conservation, as documented in the
tests.
"""


def classify_selectivity(x, x0, a, b):
    """Classifier selectivity (grade curve), Perry Eq. (20-19), p. 20-18.

        Cs = 1 - (1 - a) exp[ b (1 - X/X0) ]   for X > X0
        Cs = a                                  for X <= X0

    where a, b and X0 are constants fitted to the classifier data. Perry:
    "The agreement is especially good for wet classifying systems."

    Args:
        x: particle size X.
        x0: size constant X0.
        a: fraction bypassing to the fine product (at X <= X0).
        b: sharpness constant (> 0).

    Returns:
        Selectivity Cs: fraction of size X reporting to the coarse
        (tailings) stream.
    """
    import math
    if x <= x0:
        return a
    return 1.0 - (1.0 - a) * math.exp(-b * (x / x0 - 1.0))


def recycle_ratio(y_l, y_f, y_r):
    """Recycle ratio of a closed-circuit mill from size analyses.

    Perry Eq. (20-20), p. 20-18 (Dahl, Classifier Test Manual):
        q_R / (q_R + q_F) = R = [Y_L(X) - Y_F(X)] / [Y_R(X) - Y_F(X)]
    a constant for all X, where Y is the cumulative fraction in a stream
    (L = mill discharge, F = classifier fine product, R = tailings/recycle).

    Args:
        y_l: cumulative fraction in mill discharge at size X.
        y_f: cumulative fraction in classifier product at size X.
        y_r: cumulative fraction in classifier tailings at size X.

    Returns:
        Recycle ratio R (q_R/(q_R + q_F)).
    """
    if abs(y_r - y_f) < 1e-30:
        raise ValueError("degenerate: Y_R and Y_F identical")
    return (y_l - y_f) / (y_r - y_f)


def batch_grind_euler(w0, s_rates, breakage, dt, n_steps):
    """Batch grinding by the Euler/matrix method, Perry Eqs. (20-24), (20-28),
    (20-29), p. 20-18.

        dw_k/dt = sum_{u<=k} w_u S_u dB_{k,u} - S_k w_k      (20-24)
    integrated by steps dw_k = (dw_k/dt) dt (20-28). In matrix form
    (20-29): w_L = (I + S'B - S') w_F where S'_k = S_k dt. Mass is
    conserved when the breakage matrix B is normalized
    (sum_k dB_{k,u} = 1, Eq. 20-23).

    Args:
        w0: list of weight fractions in decreasing size order
            (index 0 = coarsest), summing to 1.
        s_rates: grinding-rate function S_k (per unit time), same length.
        breakage: lower-triangular matrix dB with breakage[k][u] = fraction
            of size u breaking into size class k (k >= u); column u must
            sum to 1 (normalized, dB_{u,u} may be non-zero per Eq. 20-23).
        dt: time step.
        n_steps: number of Euler steps.

    Returns:
        List of weight fractions after n_steps of dt.
    """
    n = len(w0)
    if len(s_rates) != n or len(breakage) != n:
        raise ValueError("dimension mismatch")
    # verify normalization of the breakage matrix
    for u in range(n):
        col_sum = sum(breakage[k][u] for k in range(u, n))
        if abs(col_sum - 1.0) > 1e-9:
            raise ValueError(f"breakage column {u} not normalized (sum {col_sum})")
    w = [float(x) for x in w0]
    for _ in range(n_steps):
        dw = [0.0] * n
        for u in range(n):
            if w[u] == 0.0 or s_rates[u] == 0.0:
                continue
            rate = s_rates[u] * w[u]
            for k in range(u, n):
                dw[k] += rate * breakage[k][u]
            dw[u] -= rate
        w = [w[k] + dw[k] * dt for k in range(n)]
    return w


def reid_solution(w0, s_rates, breakage, t):
    """Reid's analytical solution of the batch grinding equation.

    Perry Eqs. (20-25) to (20-27), p. 20-18:
        w_{L,k} = sum_u a_{k,u} exp(-Sbar_u t)              (20-25)
        a_{k,k} = w_{0,k} - sum_{u<k} a_{k,u}               (20-26)
        a_{k,u} = [ sum_{i=u}^{k-1} S_i dB_{k,i} a_{i,u} ] / (Sbar_k - Sbar_u)
                                                             (20-27)
    with the corrected rate function Sbar_u = S_u (1 - dB_{u,u}) and B
    renormalized so dB_{u,u} plays the role printed by Perry. (Perry's
    printed index notation in Eq. 20-27 is garbled in the scan; the
    recursion above is the form consistent with Eq. 20-24 and is verified
    by cross-validation against the Euler solution in the tests.)
    "The coefficients are evaluated in order since they depend on the
    coefficients already obtained for larger sizes."

    Note: for the finest class the truncated breakage matrix must have
    dB_{n,n} = 1, hence Sbar_n = 0: the last exponential is the constant
    (accumulation) term, which is what conserves mass.

    Args:
        w0: initial weight fractions (index 0 = coarsest), summing to 1.
        s_rates: rate function S_u (per unit time).
        breakage: normalized breakage matrix dB (columns sum to 1).
        t: total grinding time.

    Returns:
        List of weight fractions at time t.
    """
    import math
    n = len(w0)
    # corrected rate functions
    sbar = [s_rates[u] * (1.0 - breakage[u][u]) for u in range(n)]
    a = [[0.0] * n for _ in range(n)]
    a[0][0] = w0[0]
    for k in range(1, n):
        for u in range(k):
            total = 0.0
            for i in range(u, k):
                total += s_rates[i] * breakage[k][i] * a[i][u]
            denom = sbar[k] - sbar[u]
            if abs(denom) < 1e-15:
                raise ValueError("degenerate Sbar values need the "
                                 "repeated-root form of Reid's solution")
            a[k][u] = total / denom
        a[k][k] = w0[k] - sum(a[k][u] for u in range(k))
    w = []
    for k in range(n):
        wk = sum(a[k][u] * math.exp(-sbar[u] * t) for u in range(n))
        w.append(wk)
    return w
