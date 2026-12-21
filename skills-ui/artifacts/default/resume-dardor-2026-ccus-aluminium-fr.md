# Résumé — Évaluation technico-économique des filières CCUS pour décarboner la production d'aluminium secondaire

**Référence :** Dardor, D., Flórez-Orrego, D., Ribeiro Domingos, M.E., Germanier, R., Margni, M., Maréchal, F., *Results in Engineering* 33 (2027) 114715. DOI : 10.1016/j.rineng.2026.114715 (open access).

**Contexte :** étude menée dans le cadre du Net Zero Lab Valais avec Novelis (Sierre, Suisse), sur la base de l'usine réelle de ~250 ktAl/an.

---

## 1. Problématique

La production d'aluminium secondaire (refonte de chutes et lingots) émet **198 kgCO₂-eq/tAl** à l'état de référence : 145 kg en Scope 1 (combustion de gaz naturel, dont 48 % rien que pour le four de fusion) et 53 kg en Scope 2&3. Le point dur à décarboner est le four de fusion (>1 000 °C) ; le laminoir (fours à ~550 °C) est électrifiable (TRL 9). Stratégie hybride étudiée : électrifier le laminoir et capturer le CO₂ des fumées de la fonderie.

> **English version:** Secondary aluminium production (remelting of scrap and ingots) emits **198 kgCO₂-eq/tAl** at the baseline: 145 kg in Scope 1 (natural gas combustion, of which 48% from the melting furnace alone) and 53 kg in Scope 2&3. The hard-to-abate point is the melting furnace (>1,000 °C); the rolling mill (furnaces at ~550 °C) can be electrified (TRL 9). Hybrid strategy studied: electrify the rolling mill and capture CO₂ from the casthouse flue gases.

## 2. Méthode

**26 configurations** comparées dans une superstructure unique optimisée par **MILP sur la plateforme OSMOSE** (15 000–35 000 variables), en minimisant le coût total annualisé :

- **5 technologies de captage ponctuel :** absorption aux amines, oxycombustion (LTOF), membranes, sorbants solides MOF (CALF-20), séparation cryogénique ;
- **4 voies de gestion du CO₂ capté :** injection dans des basaltes (150 km de pipeline, minéralisation de type CarbFix), minéralisation ex-situ (serpentine → carbonates, co-produit valorisable), méthanation (SNG), production d'oléfines ;
- **3 voies de compensation/évitement :** captage direct dans l'air (DAC), boisement, substitution du gaz par l'hydrogène.

Hypothèses économiques harmonisées : gaz 0,04 €/kWh, électricité 0,10 €/kWh, taxe CO₂ 100 €/t, H₂ 5,8 €/kg ; facteurs d'émission ecoinvent v3.11 (Suisse).

## 3. Résultats principaux

- **Efficacité de captage intégrée :** 83 % (amines/membranes/MOF), 85 % (cryogénie), **98 % (oxycombustion)** ; émissions Scope 1 ramenées de 145 à ~20 kgCO₂/tAl (5 kg avec oxycombustion + injection).
- **C'est la voie aval du CO₂ — et non la technologie de captage — qui pilote l'économie :** minéralisation ~18 M€/an (coût incrémental négatif grâce au co-produit magnésite et à la taxe évitée), injection basaltique ~19,5 M€/an (proche du scénario de référence), méthanation/oléfines 30–35 M€/an, DAC ~50 M€/an. Coût nivelisé de la décarbonation : de −50 à +600 €/tCO₂.
- **L'intégration thermique change le classement des captages :** avec la chaleur résiduelle de la fonderie (pinche ~270 °C), l'oxycombustion est la plus efficace, suivie des MOF et des amines (interchangeables), puis membranes et cryogénie. Un criblage sur seules performances autonomes serait trompeur.
- **Toute filière CCUS ponctuelle est plus économique que le remplacement du gaz par l'hydrogène** aux prix actuels.
- **Pénalité thermodynamique du DAC :** travail de séparation minimal ~20 kJ/molCO₂ depuis l'air (400 ppm) contre ~5,2 kJ/mol depuis les fumées (~12 % CO₂) — facteur ~4 intrinsèque. DAC autonome ~1 150 €/tCO₂ ; boisement 240 €/tCO₂-eq mais 7 500 ha nécessaires pour 18 ktCO₂/an et pérennité incertaine.
- **Comptabilité carbone cycle de vie :** injection et minéralisation = stockage permanent ; méthanation en boucle fermée = séquestration seulement si le SNG reste dans le système ; oléfines = multifonctionnalité traitée par expansion du système (ISO 14044) — la permanence dépend du devenir des plastiques en fin de vie (incinération sans captage = aucune décarbonation effective).

## 4. Enseignements et limites

- **À retenir :** privilégier le stockage durable (injection basaltique régionale à 40–50 €/tCO₂, ou minéralisation avec co-produit) plutôt que les voies power-to-X énergivores ; réserver DAC et boisement aux émissions résiduelles ; évaluer les captages dans le contexte intégré du site, pas isolément.
- **Limites :** prix actuels (~2025) sans scénarios de sensibilité (traités dans une étude séparée des mêmes auteurs) ; mix électrique suisse très décarboné (hydro) qui favorise l'électrification — transférabilité à réévaluer ailleurs ; pureté du CO₂ non optimisée comme variable ; hétérogénéité des TRL signalée mais non intégrée à l'objectif ; infrastructures de transport de CO₂ et contraintes réglementaires suisses non coûtées.

## 5. BibTeX

```bibtex
@article{dardor2026ccus_aluminium,
  author  = {Dardor, Dareen and Fl{\'o}rez-Orrego, Daniel and Ribeiro Domingos, Meire Ellen and Germanier, Reginald and Margni, Manuele and Mar{\'e}chal, Fran{\c{c}}ois},
  title   = {Techno-economic assessment of carbon capture, utilization, and storage pathways for decarbonizing secondary aluminium production},
  journal = {Results in Engineering},
  volume  = {33},
  year    = {2027},
  pages   = {114715},
  doi     = {10.1016/j.rineng.2026.114715}
}
```
