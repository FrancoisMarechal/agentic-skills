# Ammonia (NH₃ / R717) T–s diagram with the 25 bar isobar and its saturation points

## Goal
Plot the T–s (temperature–entropy) diagram of ammonia with CoolProp, and mark the
**saturated liquid (Q=0)** and **saturated vapour (Q=1)** states on the **25 bar** line.
Note: inside the two-phase dome, the 25 bar isobar *is* an isotherm at Tsat(25 bar),
so the two-phase segment appears as a horizontal line on the T–s diagram.

## Expected key values at 25 bar (order of magnitude — the script prints exact ones)
- Tsat(25 bar) ≈ 58 °C
- s_f ≈ 1.9 kJ/(kg·K), s_g ≈ 5.0 kJ/(kg·K)  (IIR reference state)
- h_f ≈ 475 kJ/kg, h_g ≈ 1525 kJ/kg, h_fg ≈ 1050 kJ/kg
- rho_f ≈ 545 kg/m³, rho_g ≈ 16–17 kg/m³

## Setup
```bash
pip install CoolProp matplotlib numpy
```

## Script — `ammonia_Ts_25bar.py`
```python
import numpy as np
import matplotlib.pyplot as plt
from CoolProp.CoolProp import PropsSI

FLUID = "Ammonia"
Tcrit = PropsSI("Tcrit", FLUID, "", FLUID)   # K  (~405.4 K)
Pcrit = PropsSI("Pcrit", FLUID, "", FLUID)   # Pa (~11.33e6 Pa)

# ---- 1) Saturation dome: sweep P, take Q=0 and Q=1 states ----------------
P    = np.geomspace(0.5e5, 0.999 * Pcrit, 80)          # 0.5 bar -> just below Pc
Tsat = np.array([PropsSI("T", "P", p, "Q", 0, FLUID) for p in P])
sf   = np.array([PropsSI("S", "P", p, "Q", 0, FLUID) for p in P]) / 1e3   # kJ/kg/K
sg   = np.array([PropsSI("S", "P", p, "Q", 1, FLUID) for p in P]) / 1e3

# ---- 2) 25 bar isobar: saturation states ----------------------------------
P25  = 25e5
T25  = PropsSI("T", "P", P25, "Q", 0, FLUID)           # saturation temperature
s25f = PropsSI("S", "P", P25, "Q", 0, FLUID) / 1e3        # saturated liquid
s25g = PropsSI("S", "P", P25, "Q", 1, FLUID) / 1e3        # saturated vapour
h25f = PropsSI("H", "P", P25, "Q", 0, FLUID) / 1e3
h25g = PropsSI("H", "P", P25, "Q", 1, FLUID) / 1e3
r25f = PropsSI("D", "P", P25, "Q", 0, FLUID)
r25g = PropsSI("D", "P", P25, "Q", 1, FLUID)
print(f"25 bar: Tsat = {T25-273.15:.2f} C | s_f = {s25f:.4f}, s_g = {s25g:.4f} kJ/kgK | "
      f"h_f = {h25f:.1f}, h_g = {h25g:.1f}, h_fg = {h25g-h25f:.1f} kJ/kg | "
      f"rho_f = {r25f:.1f}, rho_g = {r25g:.2f} kg/m3")

# ---- 3) Plot ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 7))

# saturation dome
ax.plot(sf, Tsat - 273.15, "b-", lw=2, label="saturated liquid (Q = 0)")
ax.plot(sg, Tsat - 273.15, "r-", lw=2, label="saturated vapour (Q = 1)")
sc = PropsSI("S", "T", Tcrit, "Q", 1, FLUID) / 1e3
ax.plot(sc, Tcrit - 273.15, "ko", ms=7)
ax.annotate(f"critical point\n{Tcrit-273.15:.1f} °C, {Pcrit/1e5:.1f} bar",
            (sc, Tcrit - 273.15), textcoords="offset points", xytext=(12, -32), fontsize=9)

# background isobars for context
def isobar(p, color="0.8"):
    tt = np.linspace(233.15, Tcrit + 120, 150)
    ss = [PropsSI("S", "P", p, "T", t, FLUID) / 1e3 for t in tt]
    ax.plot(ss, tt - 273.15, color=color, lw=1)
    ax.annotate(f"{p/1e5:g} bar", (ss[-1], tt[-1] - 273.15), fontsize=8, color="0.45")

for p in [2e5, 5e5, 10e5, 15e5, 20e5, 30e5, 40e5, 60e5, 80e5]:
    isobar(p)

# 25 bar isobar, highlighted: compressed-liquid branch
tl = np.linspace(233.15, T25, 80)
ax.plot([PropsSI("S", "P", P25, "T", t, FLUID) / 1e3 for t in tl], tl - 273.15,
        "g-", lw=2.5, label="25 bar isobar (liquid & vapour branches)")
# two-phase segment = horizontal line = the 25 bar "isotherm" in the dome
ax.plot([s25f, s25g], [T25 - 273.15] * 2, "g-", lw=4,
        label="25 bar inside dome = isotherm Tsat(25 bar)")
# superheated vapour branch
tv = np.linspace(T25 + 1e-3, Tcrit + 250, 200)
ax.plot([PropsSI("S", "P", P25, "T", t, FLUID) / 1e3 for t in tv], tv - 273.15,
        "g-", lw=2.5)

# saturation points at 25 bar
ax.plot(s25f, T25 - 273.15, "o", ms=11, mfc="lime", mec="k", zorder=6)
ax.plot(s25g, T25 - 273.15, "o", ms=11, mfc="none", mec="green", mew=2.5, zorder=6)
ax.annotate(f"saturated LIQUID @ 25 bar\nT = {T25-273.15:.1f} °C | s = {s25f:.3f} kJ/kg·K",
            (s25f, T25 - 273.15), textcoords="offset points", xytext=(-175, 25),
            arrowprops=dict(arrowstyle="->"), fontsize=9,
            bbox=dict(boxstyle="round", fc="white", alpha=0.85))
ax.annotate(f"saturated VAPOUR @ 25 bar\nT = {T25-273.15:.1f} °C | s = {s25g:.3f} kJ/kg·K",
            (s25g, T25 - 273.15), textcoords="offset points", xytext=(20, 25),
            arrowprops=dict(arrowstyle="->"), fontsize=9,
            bbox=dict(boxstyle="round", fc="white", alpha=0.85))

ax.set_xlabel("specific entropy s  [kJ/(kg·K)]")
ax.set_ylabel("temperature T  [°C]")
ax.set_title("Ammonia (NH₃ / R717) — T–s diagram, 25 bar isobar highlighted")
ax.set_xlim(sf.min() - 0.4, sg.max() + 0.8)
ax.set_ylim(-80, 200)
ax.grid(alpha=0.3)
ax.legend(loc="lower right", fontsize=9)
fig.tight_layout()
fig.savefig("ammonia_Ts_25bar.png", dpi=200)
plt.show()
```

## Run
```bash
python ammonia_Ts_25bar.py     # prints the 25 bar saturation table, saves ammonia_Ts_25bar.png
```

## Notes
- **Isobar = isotherm in the dome**: at fixed pressure, boiling/condensation occurs at a
  single temperature, so the 25 bar line inside the dome is the horizontal segment at
  Tsat(25 bar) ≈ 58 °C — that segment is the "25 bar isotherm" you asked for.
- **Reference state**: CoolProp uses the IIR convention for NH₃ (h = 200 kJ/kg,
  s = 1 kJ/kg·K for saturated liquid at 0 °C). Absolute s values depend on this
  convention; differences (s_g − s_f = h_fg/T) do not.
- Quick alternative for a plain dome only (if your CoolProp has the Plots module):
  `from CoolProp.Plots import Plots; Plots("Ammonia").Ts_diagram()` — but the custom
  script above is needed to mark the 25 bar points.
- For exact engineering numbers, prefer REFPROP over CoolProp's default EOS when available.
