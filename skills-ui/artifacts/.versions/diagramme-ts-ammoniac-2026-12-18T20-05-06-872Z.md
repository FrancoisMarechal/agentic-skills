---
title: "Diagramme T–s de l'ammoniac (NH₃)"
lang: fr
---

# Diagramme température–entropie (T–s) de l'ammoniac

Diagramme de propriétés thermodynamiques de l'ammoniac pur (NH₃), construit à partir
de l'équation d'état HEOS via **CoolProp** (`pip install CoolProp numpy matplotlib`).
On y trace : le dôme de saturation liquide–vapeur, les isobares (avec le segment
horizontal en zone diphasique), les isenthalpes en vapeur surchauffée, le point
critique, et un exemple de cycle frigorifique à compression de vapeur.

## 1. Dôme de saturation et point critique

```{python}
import numpy as np
import matplotlib.pyplot as plt
from CoolProp.CoolProp import PropsSI

FLUID = "NH3"
Tcrit = PropsSI("Tcrit", FLUID)      # K
Pcrit = PropsSI("Pcrit", FLUID)      # Pa
Ttriple = PropsSI("Ttriple", FLUID)  # K
print(f"Point critique NH3 : T = {Tcrit:.2f} K ({Tcrit-273.15:.2f} °C), "
      f"p = {Pcrit/1e5:.2f} bar ; point triple : {Ttriple:.2f} K")

# Dôme de saturation : entropies du liquide saturé (Q=0) et de la vapeur saturée (Q=1)
s_liq, s_vap, T_dome = [], [], []
T = Ttriple + 0.5
while T < Tcrit - 0.01:
    try:
        s_liq.append(PropsSI("S", "T", T, "Q", 0, FLUID) / 1e3)  # kJ/kg/K
        s_vap.append(PropsSI("S", "T", T, "Q", 1, FLUID) / 1e3)
        T_dome.append(T - 273.15)                                 # °C
    except Exception:
        pass
    T += (Tcrit - Ttriple) / 800
s_liq, s_vap, T_dome = map(np.array, (s_liq, s_vap, T_dome))

s_crit = PropsSI("S", "T", Tcrit - 0.001, "Q", 0, FLUID) / 1e3
T_crit_C = Tcrit - 273.15
```

## 2. Isobares et isenthalpes

```{python}
pressures_bar = [1, 2, 3, 4, 6, 8, 10, 15, 20, 30]
T_max = 520.0  # K, limite vapeur surchauffée

def bisect_T_for_h(P, h_cible, T_lo, T_hi):
    """Température T telle que h(T, P) = h_cible (h croît avec T à p fixée)."""
    f_lo = PropsSI("H", "T", T_lo, "P", P, FLUID) - h_cible
    f_hi = PropsSI("H", "T", T_hi, "P", P, FLUID) - h_cible
    if f_lo * f_hi > 0:
        return None
    for _ in range(60):
        T_m = 0.5 * (T_lo + T_hi)
        f_m = PropsSI("H", "T", T_m, "P", P, FLUID) - h_cible
        if f_lo * f_m <= 0:
            T_hi, f_hi = T_m, f_m
        else:
            T_lo, f_lo = T_m, f_m
    return 0.5 * (T_lo + T_hi)

isobares = []   # (p_bar, T_iso_C, s_iso) en zone vapeur surchauffée + segment diphasique
for p_bar in pressures_bar:
    P = p_bar * 1e5
    if P >= Pcrit:
        continue
    Tsat = PropsSI("T", "P", P, "Q", 0, FLUID)
    sf = PropsSI("S", "T", Tsat, "Q", 0, FLUID) / 1e3
    sg = PropsSI("S", "T", Tsat, "Q", 1, FLUID) / 1e3
    Ts = np.linspace(Tsat + 0.5, T_max, 200)
    ss = np.array([PropsSI("S", "T", t, "P", P, FLUID) / 1e3 for t in Ts])
    isobares.append((p_bar, Tsat - 273.15, sf, sg, Ts - 273.15, ss))

isenthalpes = []  # (h_kJkg, s_iso, T_iso_C)
for h_kJ in [1450, 1500, 1550, 1600, 1650, 1700, 1750, 1800, 1900]:
    h = h_kJ * 1e3
    pts = []
    for P in np.linspace(1.2e5, 30e5, 120):
        if P >= Pcrit:
            continue
        Tsat = PropsSI("T", "P", P, "Q", 0, FLUID)
        T = bisect_T_for_h(P, h, Tsat + 0.3, T_max + 30)
        if T is not None:
            pts.append((PropsSI("S", "T", T, "P", P, FLUID) / 1e3, T - 273.15))
    pts.sort()
    if len(pts) > 5:
        isenthalpes.append((h_kJ, np.array([p[0] for p in pts]), np.array([p[1] for p in pts])))
```

## 3. Cycle frigorifique exemple et tracé du diagramme

Cycle à compression de vapeur : évaporation à −10 °C, condensation à 35 °C,
compression isentropique, détente isenthalpique.

```{python}
T_evap, T_cond = -10 + 273.15, 35 + 273.15
P1 = PropsSI("P", "T", T_evap, "Q", 1, FLUID)   # pression d'évaporation
P2 = PropsSI("P", "T", T_cond, "Q", 0, FLUID)   # pression de condensation
h1 = PropsSI("H", "T", T_evap, "Q", 1, FLUID)
s1 = PropsSI("S", "T", T_evap, "Q", 1, FLUID)
h2 = PropsSI("H", "S", s1, "P", P2, FLUID)       # compression isentropique 1->2
T2 = PropsSI("T", "H", h2, "P", P2, FLUID)
h3 = PropsSI("H", "T", T_cond, "Q", 0, FLUID)   # liquide saturé en sortie de condenseur
h4 = h3                                        # détente isenthalpique 3->4
s2 = PropsSI("S", "H", h2, "P", P2, FLUID) / 1e3
s3 = PropsSI("S", "T", T_cond, "Q", 0, FLUID) / 1e3
s4 = PropsSI("S", "H", h4, "P", P1, FLUID) / 1e3
T4 = PropsSI("T", "H", h4, "P", P1, FLUID)
Q4 = PropsSI("Q", "H", h4, "P", P1, FLUID)
COP = (h1 - h4) / (h2 - h1)
print(f"p_evap = {P1/1e5:.2f} bar, p_cond = {P2/1e5:.2f} bar, T2 = {T2-273.15:.1f} °C, "
      f"titre en 4 = {Q4:.2f}, COP = {COP:.2f}")

fig, ax = plt.subplots(figsize=(11, 7.5))

# Dôme de saturation
ax.fill_betweenx(T_dome, s_liq, s_vap, color="lightblue", alpha=0.4, zorder=0)
ax.plot(s_liq, T_dome, color="tab:blue", lw=2, label="liquide saturé")
ax.plot(s_vap, T_dome, color="tab:blue", lw=2, label="vapeur saturée")
ax.plot(s_crit, T_crit_C, "o", color="red", ms=8, zorder=5)
ax.annotate(f"point critique\n({T_crit_C:.1f} °C, {Pcrit/1e5:.1f} bar)",
            (s_crit, T_crit_C), textcoords="offset points", xytext=(10, -25), fontsize=9, color="red")

# Isobares
for p_bar, Tsat_C, sf, sg, Ts_C, ss in isobares:
    ax.plot([sf, sg], [Tsat_C, Tsat_C], color="tab:green", lw=1.5)      # zone diphasique
    ax.plot(ss, Ts_C, color="tab:green", lw=1.5)                        # vapeur surchauffée
    ax.annotate(f"{p_bar} bar", (ss[-1], Ts_C[-1]), textcoords="offset points",
                xytext=(4, 0), fontsize=8, color="tab:green")

# Isenthalpes (vapeur surchauffée)
for h_kJ, ss, TT in isenthalpes:
    ax.plot(ss, TT, "--", color="tab:orange", lw=1)
    ax.annotate(f"h = {h_kJ}", (ss[len(ss)//2], TT[len(TT)//2]), textcoords="offset points",
                xytext=(4, 4), fontsize=8, color="tab:orange", rotation=20)

# Cycle frigorifique 1-2-3-4
s1k = s1 / 1e3
cyc_s = [s1k, s2, s3, s4, s1k]
cyc_T = [T_evap - 273.15, T2 - 273.15, T_cond - 273.15, T4 - 273.15, T_evap - 273.15]
ax.plot(cyc_s, cyc_T, "o-", color="black", lw=2, ms=6, label="cycle frigorifique (−10 °C / 35 °C)")
for (sx, ty, lab) in [(s1k, T_evap-273.15, "1"), (s2, T2-273.15, "2"),
                      (s3, T_cond-273.15, "3"), (s4, T4-273.15, "4")]:
    ax.annotate(lab, (sx, ty), textcoords="offset points", xytext=(6, 6), fontsize=11, fontweight="bold")

# Zones
ax.text(np.mean(s_liq) - 0.35, 60, "LIQUIDE", fontsize=12, color="tab:blue", ha="right")
ax.text(np.mean(s_vap) + 0.35, 60, "VAPEUR", fontsize=12, color="tab:blue", ha="left")
ax.text(np.mean([s_liq[len(s_liq)//2], s_vap[len(s_vap)//2]]), -60,
        "mélange\nliquide–vapeur", fontsize=10, ha="center", color="navy")

ax.set_xlabel("Entropie s  [kJ·kg⁻¹·K⁻¹]")
ax.set_ylabel("Température T  [°C]")
ax.set_title("Diagramme T–s de l'ammoniac (NH₃) — courbes isobares (vert), isenthalpes (orange pointillé)\n"
             f"données CoolProp/HEOS — cycle exemple : COP = {COP:.2f}")
ax.grid(alpha=0.3)
ax.legend(loc="lower right", fontsize=9)
plt.tight_layout()
```

## Lecture du diagramme

- À l'intérieur du dôme, une isobare est **horizontale** : la température de
  saturation ne dépend que de la pression (titre x croissant de gauche à droite).
- La compression isentropique 1→2 du cycle est **verticale** (s = constante) ;
  la détente 3→4 est **isenthalpique** (h = constante, en pointillé orange).
- L'ammoniac a une chaleur latente de vaporisation élevée et une entropie de vapeur
  saturée qui décroît avec la température : c'est ce qui fait son intérêt comme
  frigorigène industriel (froid industriel, pompes à chaleur de grande puissance).
