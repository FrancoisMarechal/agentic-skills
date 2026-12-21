---
title: "Diagramme T–s de l'ammoniac (NH₃) — isobares 3 bar et 12 bar"
format:
  html: default
  pdf: default
lang: fr
---

## Objectif

Tracer le diagramme température–entropie (T–s) de l'ammoniac NH₃, frigorigène usuel des installations frigorifiques industrielles, avec :

- le **dôme de saturation** (liquide saturé / vapeur saturée) et le **point critique** (132,4 °C, 113,3 bar) ;
- deux **isobares usuelles d'un cycle frigorifique** : **3 bar** (évaporation, T_sat ≈ −9 °C) et **12 bar** (condensation, T_sat ≈ +31 °C) — horizontales dans le dôme, courbes montantes en vapeur surchauffée ;
- les **isothermes** correspondantes en pointillés (dans le dôme, isobare = isotherme).

Données : tables de saturation usuelles de NH₃ (valeurs approchées). Référence d'entropie : convention IIR, s = 1,00 kJ kg⁻¹ K⁻¹ pour le liquide saturé à −40 °C. La vapeur surchauffée est évaluée par s(T, p) ≈ s(T, 1 bar) − R·ln(p/1 bar) avec R = 0,488 kJ kg⁻¹ K⁻¹ et c_p,vapeur ≈ 2,15 kJ kg⁻¹ K⁻¹.

## Diagramme

```{python}
import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# Saturation de NH3 (tables usuelles, approx.)
# T (°C), p_sat (bar), sf, sg (kJ/kg.K)  -- réf. IIR : sf(-40 °C) = 1,00
# ============================================================
T_sat = np.array([-60, -50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50, 60,
                  70, 80, 90, 100, 110, 120, 125, 130, 132, 132.4])
p_sat = np.array([0.219, 0.409, 0.717, 1.195, 1.902, 2.908, 4.294, 6.150,
                  8.572, 11.67, 15.55, 20.33, 26.14, 33.09, 41.36, 51.04,
                  62.36, 75.45, 90.45, 100.5, 107.6, 111.5, 113.3])
sf = np.array([0.58, 0.81, 1.00, 1.20, 1.39, 1.57, 1.74, 1.91, 2.08, 2.23,
               2.38, 2.53, 2.67, 2.81, 2.94, 3.07, 3.20, 3.32, 3.50, 3.80,
               4.15, 4.55, 4.90])
sg = np.array([7.30, 7.15, 6.96, 6.79, 6.64, 6.50, 6.36, 6.24, 6.14, 6.02,
               5.93, 5.84, 5.74, 5.66, 5.57, 5.49, 5.41, 5.31, 5.20, 5.10,
               5.00, 4.94, 4.90])

# Entropie de la vapeur surchauffée : ancrage à p = 1 bar (T_sat = -33,3 °C, sg = 6,82)
R_NH3 = 0.4882      # kJ/(kg.K),  M = 17,03 g/mol
cp_v  = 2.15        # kJ/(kg.K), capacité thermique de la vapeur (approx.)
def s_sup(T_C, p_bar):
    T = np.asarray(T_C, dtype=float) + 273.15
    return 6.82 + cp_v*np.log(T/239.85) - R_NH3*np.log(p_bar)

# Pressions choisies : évaporation 3 bar, condensation 12 bar
p1, p2 = 3.0, 12.0
Tsat1, Tsat2 = -9.2, 30.9                      # °C (interpolés sur la table)
sf1 = float(np.interp(Tsat1, T_sat, sf)); sg1 = float(s_sup(Tsat1, p1))
sf2 = float(np.interp(Tsat2, T_sat, sf)); sg2 = float(s_sup(Tsat2, p2))

# ============================================================
# Tracé
# ============================================================
fig, ax = plt.subplots(figsize=(9.5, 7.5))

# --- Dôme de saturation ---
ax.plot(sf, T_sat, color='navy', lw=2, label='liquide saturé (x = 0)')
ax.plot(sg, T_sat, color='navy', lw=2, label='vapeur saturée (x = 1)')
ax.fill_betweenx(T_sat, sf, sg, color='lightblue', alpha=0.35, zorder=0)

# Point critique
ax.plot(4.90, 132.4, 'ko', ms=6, zorder=5)
ax.annotate('point critique\n132,4 °C — 113,3 bar', xy=(4.90, 132.4),
            xytext=(5.3, 138), fontsize=9,
            arrowprops=dict(arrowstyle='->', color='k'))

# --- Isobare 3 bar (évaporation) ---
T_sup = np.linspace(Tsat1, 150, 60)
ax.plot([sf1, sg1], [Tsat1, Tsat1], color='tab:red', lw=2.5)
ax.plot(s_sup(T_sup, p1), T_sup, color='tab:red', lw=2.5,
        label='isobare p = 3 bar (vapeur surchauffée)')
ax.plot(sg1, Tsat1, 'o', color='tab:red')
ax.annotate('vapeur saturée\n3 bar, −9 °C', xy=(sg1, Tsat1),
            xytext=(6.9, -35), fontsize=9, color='tab:red',
            arrowprops=dict(arrowstyle='->', color='tab:red'))

# --- Isobare 12 bar (condensation) ---
T_sup2 = np.linspace(Tsat2, 150, 60)
ax.plot([sf2, sg2], [Tsat2, Tsat2], color='tab:green', lw=2.5)
ax.plot(s_sup(T_sup2, p2), T_sup2, color='tab:green', lw=2.5,
        label='isobare p = 12 bar (vapeur surchauffée)')
ax.plot(sg2, Tsat2, 'o', color='tab:green')
ax.annotate('vapeur saturée\n12 bar, +31 °C', xy=(sg2, Tsat2),
            xytext=(6.75, 55), fontsize=9, color='tab:green',
            arrowprops=dict(arrowstyle='->', color='tab:green'))

# --- Isothermes associées (horizontales) ---
ax.axhline(Tsat1, color='tab:red', ls='--', lw=1.2, alpha=0.7)
ax.axhline(Tsat2, color='tab:green', ls='--', lw=1.2, alpha=0.7)
ax.text(0.12, Tsat1 + 2.5, 'isotherme −9 °C  (= isobare 3 bar dans le dôme)',
        fontsize=9, color='tab:red', style='italic')
ax.text(0.12, Tsat2 + 2.5, 'isotherme +31 °C  (= isobare 12 bar dans le dôme)',
        fontsize=9, color='tab:green', style='italic')

# --- Étiquettes des zones ---
ax.text(1.0, 60, 'liquide\ncomprimé', fontsize=11, ha='center', color='navy')
ax.text(4.3, -25, 'mélange\nliquide–vapeur\n(x entre 0 et 1)', fontsize=11,
        ha='center', color='navy')
ax.text(7.7, 100, 'vapeur\nsurchauffée', fontsize=11, ha='center', color='navy')

# --- Mise en forme ---
ax.set_xlim(0, 8.2)
ax.set_ylim(-70, 155)
ax.set_xlabel('Entropie spécifique  $s$  [kJ kg$^{-1}$ K$^{-1}$]', fontsize=12)
ax.set_ylabel('Température  $T$  [°C]', fontsize=12)
ax.set_title("Diagramme T–s de l'ammoniac NH$_3$ — isobares 3 bar et 12 bar\n"
             "(dans le dôme biphasé, isobare = isotherme à T_sat)", fontsize=13)
ax.grid(True, ls=':', alpha=0.6)
ax.legend(loc='lower right', fontsize=9)

plt.tight_layout()
```

## Lecture du diagramme

1. **Dôme de saturation** : entre les deux branches navy, NH₃ est un mélange liquide–vapeur à T = T_sat(p). Point critique : **132,4 °C / 113,3 bar** (s ≈ 4,9 kJ kg⁻¹ K⁻¹).
2. **Isobare 3 bar** (évaporation typique d'une chambre froide) : horizontale à **−9 °C** dans le dôme, puis courbe montante en vapeur surchauffée.
3. **Isobare 12 bar** (condensation typique, rejet de chaleur vers l'air ambiant) : horizontale à **+31 °C** dans le dôme, puis courbe montante.
4. **Dans le dôme, isobare = isotherme** : chauffer à pression constante dans le biphasé se fait à température constante (chaleur latente), d'où les segments horizontaux — c'est toute la base du cycle frigorifique à compression.
5. **Comparaison avec l'eau** : même allure de dôme, mais le dôme de NH₃ s'étend de −60 °C à +132 °C, domaine typique du froid industriel (l'eau ne sert ici que de comparaison de forme).

## Repères (valeurs approchées)

| Grandeur | p = 3 bar | p = 12 bar |
|---|---|---|
| T_sat | −9,2 °C | +30,9 °C |
| s liquide saturé (kJ/kg·K) | 1,60 | 2,26 |
| s vapeur saturée (kJ/kg·K) | 6,48 | 6,10 |
| s vapeur à 100 °C (kJ/kg·K) | 7,21 | 6,54 |
| s vapeur à 150 °C (kJ/kg·K) | 7,55 | 6,88 |

*Point critique NH₃ : T_c = 132,4 °C, p_c = 113,3 bar, s_c ≈ 4,9 kJ kg⁻¹ K⁻¹. Entropies en référence IIR (s = 1,00 kJ kg⁻¹ K⁻¹ au liquide saturé à −40 °C).*
