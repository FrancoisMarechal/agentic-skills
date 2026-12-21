# State-of-the-Art Update: CCUS pathways for decarbonizing secondary aluminium production

**Paper analyzed:** Dardor, D., Flórez-Orrego, D., Ribeiro Domingos, M.E., Germanier, R., Margni, M., Maréchal, F. — *Techno-economic assessment of carbon capture, utilization, and storage pathways for decarbonizing secondary aluminium production*, Results in Engineering 33 (2027) 114715. DOI: 10.1016/j.rineng.2026.114715 (open access, CC BY 4.0).

**Field placement:** Process systems engineering × energy & climate transition — point-source CCUS, heat integration, MILP superstructure optimization (OSMOSE platform), techno-economic + life-cycle assessment. Directly on the IPESE research line (Net Zero Lab Valais / Novelis collaboration).

---

## 🔍 Highlights

- **Systemic, not technology-by-technology:** 26 decarbonization configurations (1 base case + 5 capture technologies × 4 CO₂ management routes + DAC/afforestation compensation + 2 hydrogen fuel-switch options) evaluated in one MILP superstructure on the OSMOSE platform (15,000–35,000 variables; 13,000–34,000 constraints), minimizing total annualized cost with heat-cascade and power-balance constraints. *(Impact: E/Ec — method)*
- **Capture efficiency (integrated, not stand-alone):** amines / membranes / MOF sorbents ≈ 83%, cryogenic ≈ 85%, **oxyfuel ≈ 98%** of direct (Scope 1) emissions; Scope 1 drops from 145 to ~20 kgCO₂/tAl (down to 5 kgCO₂/tAl for oxyfuel + injection). *(Impact: E)*
- **Downstream CO₂ management — not the capture step — drives economics:** costs cluster by utilization route. **Mineralization is cheapest (~18 M€/yr, below the gas baseline, thanks to magnesite co-product revenue at 200 €/t + avoided 100 €/tCO₂ tax); basaltic injection ~19.5 M€/yr (near baseline); methanation/olefins 30–35 M€/yr; DAC ~50 M€/yr.** Levelized cost of decarbonization spans **−50 to +600 €/tCO₂**. *(Impact: Ec/E)*
- **Heat integration reshuffles the capture ranking:** stand-alone energy demand would rank technologies differently; once plant waste heat (pinch ~270 °C) is exploited, **oxyfuel is most efficient, then MOFs/amines (interchangeable), membranes, cryogenic last**. Stand-alone screening is misleading for high-temperature industry. *(Impact: E — method)*
- **All point-source CCUS beats hydrogen fuel-switching** for the melter under current prices (H₂ at 5.8 €/kg or on-site AEL at 55 kWh/kgH₂, electricity 0.10 €/kWh): H₂ routes cost ~2× mineralization/injection. *(Impact: Ec)*
- **Thermodynamic floor explains DAC penalty:** minimum separation work ~20 kJ/molCO₂ from air (400 ppm) vs ~5.2 kJ/molCO₂ from furnace flue gas (~12 vol% CO₂) — a ~4× intrinsic penalty, technology-independent. DAC stand-alone ~1,150 €/tCO₂; integrated levelized 800–900 €/tCO₂; afforestation 240 €/tCO₂-eq but needs **7,500 ha for 18 ktCO₂/yr** and has permanence uncertainty. *(Impact: E/Ec)*
- **Life-cycle carbon accounting matters for CCU:** olefins co-production (3.4 kt/yr alongside 250 ktAl/yr) handled by system expansion (ISO 14044, ecoinvent 3.11): ~40 kWh/tAl and ~30 kgCO₂-eq/tAl attributed to olefins; aluminium alone ≈ 1,370 kWh/tAl and 33 kgCO₂-eq/tAl. End-of-life fate of plastics (incineration ± capture, landfill, closed-loop recycling) decides whether CCU is permanent sequestration or delayed re-emission. *(Impact: E — method)*

---

## 📊 Detailed Analysis

### 1. Problem statement and case study
Secondary aluminium (remelting of scrap + ingots, 250 ktAl/yr plant modeled on Novelis Sierre, CH) emits **198 kgCO₂-eq/tAl** at baseline: 145 Scope 1 (natural gas furnaces; the melter alone = 48% of plant emissions) + 53 Scope 2&3. The hard-to-abate point is the >1,000 °C melter; the rolling mill (pusher/ACL furnaces ~550 °C) is electrified (TRL 9 electric convection, 85% efficiency; Novelis Sierre already commissioning one, −4,500 tCO₂/yr). Hybrid strategy: electrify rolling + capture cast-house flue gas.

### 2. Method (Analyse → Generate)
- **Superstructure (Fig. 3):** 5 point-source capture ETs — amine absorption (35 wt% amine, 90% capture, 95 mol% purity, 1.0 kWh_th + 0.015 kWh_EE/kgCO₂), low-temperature oxyfuel (LTOF with flue-gas recirculation, cryogenic ASU 0.40 kWh/Nm³O₂ → 0.46 kWh_EE/kgCO₂), 2-stage hollow-fiber membranes (Aqualung, 0.37 kWh_EE/kgCO₂), CALF-20 MOF rapid-cycle TSA (SVANTE VeloxoTherm, 0.22 kWh_th + 0.20 kWh_EE/kgCO₂), cryogenic packed beds (−140 °C, ≥99% capture, 1.0 kWh_EE/kgCO₂) — × 4 downstream routes: pipeline (150 km, 75–150 bar, 0.105 kWh_EE/kgCO₂ compression) + CarbFix-style basaltic injection (25 bar partial pressure, 27 kgH₂O/kgCO₂, mineralization < 2 yr); ex-situ aqueous mineralization of serpentine (115 bar, 155 °C, exothermic −64 kJ/molCO₂, 74% conversion, products MgCO₃/CaCO₃/SiO₂); methanation (Sabatier, Topsoe TREMP⁺ 3-stage, 30 bar, 10 kWh_EE/kgCO₂ for electrolysis); CO₂-to-olefins (rWGS → MeOH → MTO/SAPO-34, 10.2 kWh_EE/kgCO₂). Plus compensation: DAC (Climeworks TVSA, 1.67 kWh_th + 0.25 kWh_EE/kgCO₂, scaled to 18 ktCO₂/yr), afforestation (240 tCO₂/ha net over 100 yr), H₂ fuel switch (AEL or 5.8 €/kg pipeline).
- **Optimization:** MILP on OSMOSE (AMPL/CPLEX-CBC), objective = min total annualized cost (Eq. 7) with heat cascade (Eq. 8), power balance (Eq. 9), unit existence/load bounds (Eqs. 10–11). Annualization factor 0.078 (6%, 25 yr). Prices: NG 0.04 €/kWh, electricity 0.10 €/kWh, CO₂ tax 100 €/t, H₂ 5.8 €/kg. Emission factors from ecoinvent v3.11 (CH): NG 201.8 gCO₂/kWh direct + 63.47 indirect; CH MV electricity 20.87 g/kWh; H₂ 38.26 g/kWh indirect.
- **KPIs:** energy (kWh/tAl), renewable share, Scope 1 & 2, incremental TOTEX (M€/yr), TRL.

### 3. Key results (Interpret)
- Capture efficiency is utilization-independent: 83% (amines/membranes/MOFs), 85% (cryo), **98% (oxyfuel)** — lower than stand-alone ratings because of furnace door leakage; realistic integrated values.
- **Cost clustering by downstream route** (±5% within route): mineralization ~18 M€/yr (negative incremental cost — co-product + tax avoidance), injection ~19.5 M€/yr, methanation +19 M€/yr incremental, olefins +11 M€/yr incremental, DAC ~50 M€/yr total, H₂ switch ~2× mineralization. Energy demand: −17% (oxyfuel+injection) to +37% (cryo+olefins) vs 1,100 kWh/tAl base case; methanation +10%, olefins +22%. Renewable share ~50% (CH hydro mix) up to 77% (methanation).
- **Heat integration effect:** amine capture benefits most from casthouse waste heat for solvent regeneration; MOF TSA needs RAM electricity; membranes/cryo are electricity-dominated and don't benefit → integrated ranking: oxyfuel > MOF ≈ amines > membranes > cryogenic.
- **Sequestration cost via pipeline+basalt injection: 40–50 €/tCO₂** (at 0.10–0.15 €/kWh) vs up to ~700 €/tCO₂ for liquefaction + shipping to Iceland/Norway.
- **LCA carbon accounting:** injection and mineralization = permanent (geological / stable carbonates >100 yr); methanation on-site = closed carbon loop (only sequestration if SNG stays in-system and is re-captured); olefins = multifunctional, system expansion per ISO 14044; permanence then depends on plastics end-of-life (incineration w/o capture = no decarbonization; landfill 10% leakage → ~6 kgCO₂/tAl residual; closed-loop recycling = effective permanent storage).

### 4. Relevance to our work (IPESE / OSMOSE / Novelis line)
- The paper **runs on the OSMOSE MILP platform developed in-house** (ROSMOOSE web tool, refs [87,88]) — a direct showcase of the ET superstructure + heat cascade + extended variables (CAPEX/OPEX/CO₂) workflow; 15k–35k variables is a realistic scale for industrial case studies.
- Continues the lab's aluminium decarbonization series: review [3] (Energy Strategy Rev. 2025), systemic waste-heat study [4] (Energy Convers. Manag. 2025, pinch ~270 °C of the same plant), price-uncertainty study [74] (Energy Convers. Manag. 2026), ESCAPE contributions [6,21,76].
- Industrial anchor: **Net Zero Lab Valais with Novelis (world's largest secondary aluminium producer), Sierre** — real site data, electric pusher furnace commissioning 2026.
- Methodological contributions reusable beyond aluminium: (i) integrated vs stand-alone capture ranking under heat integration; (ii) thermodynamic lower bound for DAC vs point source; (iii) system-expansion LCA for CO₂-to-products with end-of-life scenarios; (iv) harmonized TOTEX_inc comparison across 26 pathways.

### 5. Gaps / limitations (reviewer perspective)
- Present-day (≈2025) prices only; no scenario/sensitivity on CO₂ tax, gas price, or electricity price within this paper (covered separately in ref [74]); financing, subsidies, market volatility excluded by design.
- CO₂ purity treated as technology-specific prerequisite, not an optimization variable — misses trade-offs between capture purity and downstream cost.
- Swiss CH electricity mix (hydro-dominated, 20.87 gCO₂/kWh) flatters electrification/H₂ pathways — **transferability to carbon-intensive grids must be re-assessed** (authors flag this).
- DAC scaled to only 18 ktCO₂/yr (casthouse residual), not full-plant footprint; afforestation assessed separately (excluded from KPI parallel-coordinates), land cost excluded (240 €/tCO₂-eq) and permanence uncertain.
- TRL heterogeneity flagged but not integrated into the objective — cryogenic/MOF at lower TRL vs oxyfuel demonstrated at 50 t scale.
- H₂ combustion in melters: material-quality risks (Al oxidation, H dissolution) noted; TRL 5 for aluminium.
- Water demand for CarbFix injection (27 kgH₂O/kgCO₂) and 150 km pipeline assumed available regionally (Valais/Italy border) — infrastructure and regulatory constraints (ref [44]) not costed.

### 6. Actionable insights
- **For research:** extend the superstructure with the announced next ETs (micro-algae, methane pyrolysis, biofuels); add CO₂ purity as a decision variable; couple with price-uncertainty scenarios from [74]; test the framework on other high-temperature fuel-fired sectors (steel reheating, glass, lime) where flue-gas + heat-integration conditions are comparable.
- **For the OSMOSE ET platform:** this case is a strong benchmark/example for the DSL and JSON problem definition (26 configurations, 15k–35k variables) — candidate example for skill documentation and teaching.
- **For policy/industry (Novelis, Swiss context):** prioritize durable storage (basalt injection 40–50 €/tCO₂ via regional pipeline, or ex-situ mineralization with carbonate co-product) over power-to-X; point-source capture is 4× thermodynamically cheaper than DAC — reserve DAC/afforestation for residual/historic emissions; hydrogen fuel-switch only if cheap renewable H₂ (< current 5.8 €/kg) or regulatory pressure.
- **For LCA practice:** always run end-of-life scenarios for CCU products; system expansion results are sensitive to the reference olefin process (2.8 kWh/kg, 2.1 kgCO₂-eq/kg).

---

## 📚 BibTeX

```bibtex
@article{dardor2026ccus_aluminium,
  author  = {Dardor, Dareen and Fl{\'o}rez-Orrego, Daniel and Ribeiro Domingos, Meire Ellen and Germanier, Reginald and Margni, Manuele and Mar{\'e}chal, Fran{\c{c}}ois},
  title   = {Techno-economic assessment of carbon capture, utilization, and storage pathways for decarbonizing secondary aluminium production},
  journal = {Results in Engineering},
  volume  = {33},
  year    = {2027},
  pages   = {114715},
  doi     = {10.1016/j.rineng.2026.114715},
  tags    = {CCUS, aluminium, secondary aluminium, process integration, MILP, OSMOSE, mineralization, oxyfuel, DAC, techno-economic, LCA}
}
```

**Related lab references cited in the paper:** [3] Dardor et al., Energy Strategy Rev. 61 (2025) 101853 — aluminium decarbonization review; [4] Flórez-Orrego et al., Energy Convers. Manag. 341 (2025) 120021 — systemic waste-heat/carbon-management study of the same Novelis Sierre plant; [74] Dardor et al., Energy Convers. Manag. 348 (2026) 120579 — energy-price uncertainty; [87] Dardor et al., Energy 304 (2024) 132182 — ROSMOSE web tool (OSMOSE).
