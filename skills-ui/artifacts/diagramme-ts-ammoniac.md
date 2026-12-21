---
title: "Diagramme T–s de l'ammoniac (NH₃)"
subtitle: "Dôme de saturation, isobares, lignes de titre et cycle frigorifique — tracé avec CoolProp (Python)"
lang: fr
format:
  pdf:
    toc: true
---

# Objectif

Tracer le **diagramme température–entropie (T–s)** de l'ammoniac (NH₃, fluide frigorigène R717) à partir de ses propriétés thermodynamiques, puis y projeter un **cycle frigorifique à compression de vapeur** pour illustrer la lecture du diagramme.

# Données de référence de l'ammoniac

| Propriété | Valeur |
|---|---|
| Température critique | 405,56 K (132,4 °C) |
| Pression critique | 11,33 MPa (113,3 bar) |
| Point triple | 195,41 K (−77,7 °C), 6,08 kPa |
| Température d'ébullition normale (1 atm) | −33,3 °C |

# Méthode

Toutes les propriétés sont calculées avec **CoolProp** via `PropsSI` (équations d'état de Lemmon et al. pour NH₃) :

- dôme de saturation : balayage des pressions du point triple à la pression critique, propriétés à `Q = 0` (liquide saturé) et `Q = 1` (vapeur saturée) ;
- isobares : segment horizontal à `T = T_sat` dans la zone diphasique, puis courbes en liquide comprimé et en vapeur surchauffée ;
- lignes de titre `x = cte` : `s = s_f + x·(s_g − s_f)` à chaque pression.

Installation : `pip install CoolProp matplotlib numpy`

# Diagramme T–s : dôme, isobares et lignes de titre

```{python}
import numpy as np
import matplotlib.pyplot as plt
from CoolProp.CoolProp import PropsSI

FLUID = "NH3"
T_crit = PropsSI("Tcrit", FLUID)   # K
P_crit = PropsSI("Pcrit", FLUID)   # Pa
T_trip, P_trip = 195.41, 6.08e3    # point triple (K, Pa)

def sat_props(p):
    """Propriétés de saturation à la pression p (Pa)."""
    T   = PropsSI("T", "P", p, "Q", 0, FLUID)
    s_f = PropsSI("S", "P", p, "Q", 0, FLUID)   # J/(kg·K)
    s_g = PropsSI("S", "P", p, "Q", 1, FLUID)
    return T, s_f, s_g

# --- Dôme de saturation ---
p_dome = np.geomspace(P_trip * 1.02, P_crit * 0.995, 500)
T_dome, sf_dome, sg_dome = np.array([sat_props(p) for p in p_dome]).T

# --- Isobares choisies (Pa) ---
p_iso = np.array([0.1, 0.2, 0.5, 1.0, 2.0, 4.0, 8.0, 12.0]) * 1e5
T_max = 480.0  # K, limite vapeur surchauffée

fig, ax = plt.subplots(figsize=(9.5, 7))

# Dôme de saturation
ax.plot(sf_dome/1e3, T_dome - 273.15, "k-", lw=1.8, label="liquide saturé (x = 0)")
ax.plot(sg_dome/1e3, T_dome - 273.15, "k-", lw=1.8, label="vapeur saturée (x = 1)")

# Lignes de titre constant x dans le dôme
for x in [0.2, 0.4, 0.6, 0.8]:
    s_x = sf_dome + x * (sg_dome - sf_dome)
    ax.plot(s_x/1e3, T_dome - 273.15, "k--", lw=0.7, alpha=0.6)
    ax.annotate(f"x = {x}", (s_x[-1]/1e3, T_dome[-1] - 273.15),
                fontsize=8, ha="right", va="bottom")

# Isobares
for p in p_iso:
    T_s, s_f, s_g = sat_props(p)
    ax.plot([s_f/1e3, s_g/1e3], [T_s - 273.15]*2, "b-", lw=1.2)          # diphasique
    T_liq = np.linspace(T_trip, T_s, 40)                                    # liquide comprimé
    ax.plot([PropsSI("S","P",p,"T",T,FLUID)/1e3 for T in T_liq],
            T_liq - 273.15, "b-", lw=1.2)
    T_vap = np.linspace(T_s, T_max, 60)                                     # vapeur surchauffée
    s_vap = [PropsSI("S","P",p,"T",T,FLUID)/1e3 for T in T_vap]
    ax.plot(s_vap, T_vap - 273.15, "b-", lw=1.2)
    ax.annotate(f"{p/1e5:g} bar", (s_vap[-1], T_vap[-1] - 273.15),
                fontsize=8, color="b", va="center")

# Point critique
s_c = (sf_dome[-1] + sg_dome[-1]) / 2 / 1e3
ax.plot(s_c, T_crit - 273.15, "ko")
ax.annotate(f"point critique\n{T_crit-273.15:.1f} °C, {P_crit/1e6:.2f} MPa",
            (s_c, T_crit - 273.15), textcoords="offset points", xytext=(-10, 12),
            fontsize=9, ha="right",
            arrowprops=dict(arrowstyle="->", lw=0.8))

ax.set_xlabel("Entropie spécifique  s  [kJ/(kg·K)]")
ax.set_ylabel("Température  T  [°C]")
ax.set_title("Diagramme T–s de l'ammoniac (NH₃) — dôme de saturation et isobares")
ax.grid(alpha=0.3)
ax.legend(loc="lower right")
ax.set_xlim(left=sf_dome[0]/1e3 - 0.2)
```

# Exemple : cycle frigorifique à compression de vapeur sur le diagramme T–s

Cycle de référence : évaporation à **−15 °C**, condensation à **30 °C**.

- 1 → 2 : compression **isentropique** (s = cte) de la vapeur saturée de `P_evap` à `P_cond` ;
- 2 → 3 : condensation **isobare** jusqu'au liquide saturé ;
- 3 → 4 : détente **isenthalpique** (h = cte, vanne de détente) ;
- 4 → 1 : évaporation **isobare** à `T = −15 °C`.

```{python}
# --- Pressions de fonctionnement ---
T_evap, T_cond = -15.0 + 273.15, 30.0 + 273.15
P_evap = PropsSI("P", "T", T_evap, "Q", 1, FLUID)
P_cond = PropsSI("P", "T", T_cond, "Q", 1, FLUID)

# --- États du cycle ---
h1 = PropsSI("H", "P", P_evap, "Q", 1, FLUID); s1 = PropsSI("S", "P", P_evap, "Q", 1, FLUID); T1 = T_evap
h2 = PropsSI("H", "P", P_cond, "S", s1,   FLUID); s2 = s1;                                   T2 = PropsSI("T", "P", P_cond, "S", s1, FLUID)
h3 = PropsSI("H", "P", P_cond, "Q", 0, FLUID); s3 = PropsSI("S", "P", P_cond, "Q", 0, FLUID); T3 = T_cond
h4 = h3;                                   s4 = PropsSI("S", "P", P_evap, "H", h4, FLUID);  T4 = PropsSI("T", "P", P_evap, "H", h4, FLUID)
x4 = PropsSI("Q", "P", P_evap, "H", h4, FLUID)

q_froid = h1 - h4          # effet frigorifique (J/kg)
w_comp  = h2 - h1          # travail du compresseur (J/kg)
COP     = q_froid / w_comp

print(f"P_evap = {P_evap/1e5:.3f} bar   P_cond = {P_cond/1e5:.3f} bar")
print(f"T2 (refoulement) = {T2-273.15:.1f} °C")
print(f"titre en vapeur après détente : x4 = {x4:.3f}")
print(f"q_froid = {q_froid/1e3:.1f} kJ/kg   w_comp = {w_comp/1e3:.1f} kJ/kg   COP = {COP:.2f}")

# --- Tracé du cycle sur le diagramme T–s ---
fig2, ax2 = plt.subplots(figsize=(9.5, 7))
ax2.plot(sf_dome/1e3, T_dome - 273.15, "k-", lw=1.5)
ax2.plot(sg_dome/1e3, T_dome - 273.15, "k-", lw=1.5)
for p in [P_evap, P_cond]:
    T_s, s_f, s_g = sat_props(p)
    ax2.plot([s_f/1e3, s_g/1e3], [T_s - 273.15]*2, "b-", lw=1)
    T_vap = np.linspace(T_s, T_max, 60)
    s_vap = [PropsSI("S","P",p,"T",T,FLUID)/1e3 for T in T_vap]
    ax2.plot(s_vap, T_vap - 273.15, "b-", lw=1)
    ax2.annotate(f"{p/1e5:.2f} bar", (s_vap[-1], T_vap[-1] - 273.15),
                 fontsize=8, color="b", va="center")

# 1->2 compression isentropique
ax2.plot([s1/1e3, s2/1e3], [T1-273.15, T2-273.15], "r-", lw=2)
# 2->3 condensation isobare (chemin réel le long de l'isobare P_cond)
T_cp = np.linspace(T2, T_cond, 40)
ax2.plot([PropsSI("S","P",P_cond,"T",T,FLUID)/1e3 for T in T_cp], T_cp - 273.15, "r-", lw=2)
# 3->4 détente isenthalpique
p_det = np.linspace(P_cond, P_evap, 40)
ax2.plot([PropsSI("S","P",p,"H",h3,FLUID)/1e3 for p in p_det],
         [PropsSI("T","P",p,"H",h3,FLUID) for p in p_det] - 273.15 + 273.15*0, "r--", lw=2)
# 4->1 évaporation isobare
ax2.plot([s4/1e3, s1/1e3], [T4-273.15, T1-273.15], "r-", lw=2)

for (s, T, lab) in [(s1,T1,"1"), (s2,T2,"2"), (s3,T3,"3"), (s4,T4,"4")]:
    ax2.plot(s/1e3, T-273.15, "ro", ms=6)
    ax2.annotate(lab, (s/1e3, T-273.15), textcoords="offset points",
                 xytext=(7, 7), fontsize=12, color="r", fontweight="bold")

ax2.set_xlabel("Entropie spécifique  s  [kJ/(kg·K)]")
ax2.set_ylabel("Température  T  [°C]")
ax2.set_title(f"Cycle frigorifique NH₃ projeté sur le diagramme T–s  (COP = {COP:.2f})")
ax2.grid(alpha=0.3)
ax2.set_xlim(left=sf_dome[0]/1e3 - 0.2)
```

# Lecture du diagramme

- **À gauche du dôme** : liquide (comprimé si sous la courbe de saturation) ; **à droite** : vapeur surchauffée ; **à l'intérieur** : mélange liquide–vapeur à `T = T_sat(p)`, la position horizontale donne le titre `x`.
- **Au sommet du dôme** : le point critique (132,4 °C, 113,3 bar) au-delà duquel liquide et vapeur ne sont plus distinguables.
- **Isobares** : horizontales dans le dôme (changement de phase à T constante), quasi verticales en liquide, ascendantes en vapeur surchauffée.
- **Cycle frigorifique** : l'aire intérieure du cycle 1-2-3-4 n'a pas de signification énergétique directe en T–s (contrairement au diagramme de Clapeyron p–h), mais le diagramme montre bien la surchauffe au refoulement (état 2), le titre `x4` après détente (zone diphasique) et l'effet frigorifique `q_froid = h1 − h4`.
- Le COP obtenu (typiquement 3 à 6 pour ces niveaux de température) est le rapport `q_froid / w_comp` ; il croît quand l'écart `T_cond − T_evap` diminue.

# Remarques et variantes

- Pour une **pompe à chaleur NH₃** (chauffage, ex. 35/70 °C), on lit directement sur le diagramme la température de refoulement `T2` et la pertinence de la récupération de chaleur de surchauffe entre 2 et la condensation.
- On peut compléter le diagramme par des **isenthalpes** (`h = cte`) pour lire directement `q_froid` et `w_comp` graphiquement.
- La comparaison avec d'autres frigorigènes (CO₂/R744, propane/R290) se fait sur le même canevas : le CO₂ a un point critique bas (31 °C), ce qui impose souvent un cycle transcritique.
