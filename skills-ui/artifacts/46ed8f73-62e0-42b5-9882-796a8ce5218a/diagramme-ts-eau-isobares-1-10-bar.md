---
title: "Diagramme T–s de l'eau pure — isobares 1 bar et 10 bar"
format:
  html: default
  pdf: default
lang: fr
---

## Objectif
 ceci est un **test**

Tracer le diagramme température–entropie (T–s) de l'eau pure avec :

- le **dôme de saturation** (courbes de liquide saturé et de vapeur saturée, point critique) ;
- l'**isobare 1 bar** et l'**isobare 10 bar** : horizontales dans le dôme biphasé, courbes montantes en vapeur surchauffée ;
- les **isothermes correspondantes** (99,6 °C et 179,9 °C) : dans le dôme biphasé, isobare et isotherme sont confondues (T = T_sat(p)) ; en vapeur surchauffée, l'isotherme est une horizontale.

Données : tables de vapeur d'eau (valeurs usuelles, précision ~0,1 %).

## Diagramme

```{python}
import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# Données de saturation de l'eau (tables vapeur)
# T (°C), p_sat (bar), s_liquide sf, s_vapeur sg  [kJ/(kg.K)]
# ============================================================
T_sat = np.array([0.01, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 120, 140,
                  160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 374.14])
p_sat = np.array([0.00611, 0.01228, 0.02339, 0.04246, 0.07384, 0.12352, 0.19940,
                  0.31180, 0.47390, 0.70140, 1.01325, 1.9854, 3.6136, 6.1814,
                  10.027, 15.549, 23.198, 33.478, 46.943, 64.202, 85.927,
                  112.89, 146.05, 186.75, 220.9])
sf = np.array([0.0000, 0.1510, 0.2966, 0.4369, 0.5725, 0.7038, 0.8313, 0.9549,
               1.0753, 1.1925, 1.3069, 1.5276, 1.7390, 1.9425, 2.1396, 2.3309,
               2.5178, 2.6985, 2.8763, 3.0534, 3.2260, 3.4028, 3.5830, 3.7734, 4.429])
sg = np.array([9.156, 8.9009, 8.6672, 8.4533, 8.2570, 8.0767, 7.9085, 7.7540,
               7.6122, 7.4783, 7.3549, 7.1296, 6.9299, 6.7502, 6.5857, 6.4323,
               6.2849, 6.1437, 6.0040, 5.8677, 5.7045, 5.5446, 5.3361, 5.0536, 4.429])

# Vapeur surchauffée : s (kJ/kg.K) en fonction de T (°C)
# p = 1 bar  (0,1 MPa)
T_1bar  = [100, 150, 200, 250, 300, 400, 500]
s_1bar  = [7.3549, 7.613, 7.8343, 8.0333, 8.2158, 8.5435, 8.8342]
# p = 10 bar (1 MPa)
T_10bar = [180, 200, 250, 300, 350, 400, 500]
s_10bar = [6.5857, 6.6940, 6.9246, 7.1229, 7.3011, 7.4651, 7.7622]

# Propriétés de saturation aux deux pressions demandées
T_1bar_sat,  sf_1,  sg_1  = 99.63, 1.3069, 7.3549   # p = 1 bar
T_10bar_sat, sf_10, sg_10 = 179.88, 2.1396, 6.5857  # p = 10 bar

# ============================================================
# Tracé
# ============================================================
fig, ax = plt.subplots(figsize=(9.5, 7.5))

# --- Dôme de saturation ---
ax.plot(sf, T_sat, color='navy', lw=2, label='liquide saturé (x = 0)')
ax.plot(sg, T_sat, color='navy', lw=2, label='vapeur saturée (x = 1)')
ax.fill_betweenx(T_sat, sf, sg, color='lightblue', alpha=0.35, zorder=0)

# Point critique
ax.plot(4.429, 374.14, 'ko', ms=6, zorder=5)
ax.annotate('point critique\n374,1 °C — 220,9 bar', xy=(4.429, 374.14),
            xytext=(5.0, 385), fontsize=9,
            arrowprops=dict(arrowstyle='->', color='k'))

# --- Isobare 1 bar ---
# branche liquide (≈ courbe de liquide saturé), segment biphasé, branche surchauffée
ax.plot([sf_1, sg_1], [T_1bar_sat, T_1bar_sat], color='tab:red', lw=2.5)
ax.plot(s_1bar, T_1bar, color='tab:red', lw=2.5,
        label='isobare p = 1 bar (vapeur surchauffée)')
ax.plot(sg_1, T_1bar_sat, 'o', color='tab:red')
ax.annotate('vapeur saturée\n1 bar, 99,6 °C', xy=(sg_1, T_1bar_sat),
            xytext=(7.75, 70), fontsize=9, color='tab:red',
            arrowprops=dict(arrowstyle='->', color='tab:red'))

# --- Isobare 10 bar ---
ax.plot([sf_10, sg_10], [T_10bar_sat, T_10bar_sat], color='tab:green', lw=2.5)
ax.plot(s_10bar, T_10bar, color='tab:green', lw=2.5,
        label='isobare p = 10 bar (vapeur surchauffée)')
ax.plot(sg_10, T_10bar_sat, 'o', color='tab:green')
ax.annotate('vapeur saturée\n10 bar, 179,9 °C', xy=(sg_10, T_10bar_sat),
            xytext=(6.9, 215), fontsize=9, color='tab:green',
            arrowprops=dict(arrowstyle='->', color='tab:green'))

# --- Isothermes (horizontales) associées ---
ax.axhline(T_1bar_sat, color='tab:red', ls='--', lw=1.2, alpha=0.7)
ax.axhline(T_10bar_sat, color='tab:green', ls='--', lw=1.2, alpha=0.7)
ax.text(0.15, T_1bar_sat + 4, 'isotherme 99,6 °C  (= isobare 1 bar dans le dôme)',
        fontsize=9, color='tab:red', style='italic')
ax.text(0.15, T_10bar_sat + 4, 'isotherme 179,9 °C  (= isobare 10 bar dans le dôme)',
        fontsize=9, color='tab:green', style='italic')

# --- Étiquettes des zones ---
ax.text(0.35, 250, 'liquide\ncomprimé', fontsize=11, ha='center', color='navy')
ax.text(4.4, 120, 'mélange\nliquide–vapeur\n(x entre 0 et 1)', fontsize=11,
        ha='center', color='navy')
ax.text(8.75, 420, 'vapeur\nsurchauffée', fontsize=11, ha='center', color='navy')

# --- Mise en forme ---
ax.set_xlim(0, 9.6)
ax.set_ylim(0, 520)
ax.set_xlabel('Entropie spécifique  $s$  [kJ kg$^{-1}$ K$^{-1}$]', fontsize=12)
ax.set_ylabel('Température  $T$  [°C]', fontsize=12)
ax.set_title("Diagramme T–s de l'eau pure — isobares 1 bar et 10 bar\n"
             "(dans le dôme biphasé, isobare = isotherme à T_sat)", fontsize=13)
ax.grid(True, ls=':', alpha=0.6)
ax.legend(loc='lower right', fontsize=9)

plt.tight_layout()
```

## Lecture du diagramme

1. **Dôme de saturation** : à l'intérieur, le mélange liquide–vapeur existe à température constante pour une pression donnée. La vapeur surchauffée se trouve à droite de la branche de vapeur saturée.
2. **Isobare 1 bar** : horizontale à **T_sat = 99,6 °C** dans le dôme (c'est aussi l'isotherme 99,6 °C), puis courbe montante en vapeur surchauffée.
3. **Isobare 10 bar** : horizontale à **T_sat = 179,9 °C** dans le dôme (isotherme 179,9 °C), puis courbe montante en vapeur surchauffée.
4. **Dans le dôme biphasé, isobare et isotherme sont confondues** : un changement de pression à l'intérieur du dôme s'accompagne d'un changement de T_sat, et inversement. En vapeur surchauffée, au contraire, l'isotherme est horizontale tandis que l'isobare monte (à pression fixée, chauffer la vapeur augmente T et s).
5. **Point critique** : 374,1 °C et 220,9 bar, où liquide et vapeur saturés ont la même entropie (s = 4,43 kJ kg⁻¹ K⁻¹) et où le dôme se referme.

## Données utilisées (repères)

| Grandeur | p = 1 bar | p = 10 bar |
|---|---|---|
| T_sat | 99,63 °C | 179,88 °C |
| s liquide saturé (kJ/kg·K) | 1,307 | 2,140 |
| s vapeur saturée (kJ/kg·K) | 7,355 | 6,586 |
| s vapeur à 300 °C (kJ/kg·K) | 8,216 | 7,123 |
| s vapeur à 500 °C (kJ/kg·K) | 8,834 | 7,762 |
