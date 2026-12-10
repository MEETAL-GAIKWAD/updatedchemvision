# ChemVision AI — Curated Reaction Library

All 17 reactions in `backend/app/services/common_reactions.py` are atom-conserved, charge-balanced, and verified with RDKit `2024.9.4` ETKDGv3 3D conformer generation.

## Easy Reactions (7)

| ID | Reaction Name | Balanced Equation | Category | Catalyst / Key Conditions |
|---|---|---|---|---|
| `rxn_easy_hydrogen_combustion` | Hydrogen Combustion | `2H2 + O2 -> 2H2O` | Combustion | Ignition (~500–570 °C), exothermic |
| `rxn_easy_acid_base_neutralization` | Acid–Base Neutralization | `HCl + NaOH -> NaCl + H2O` | Neutralization | Aqueous, room temperature |
| `rxn_easy_ethene_hydrogenation` | Ethene Hydrogenation | `C2H4 + H2 -> C2H6` | Hydrogenation | Ni / Pd / Pt catalyst, 1–5 atm H₂ |
| `rxn_easy_methane_combustion` | Methane Combustion | `CH4 + 2O2 -> CO2 + 2H2O` | Combustion | Ignition source, excess O₂ |
| `rxn_easy_water_electrolysis` | Water Electrolysis | `2H2O -> 2H2 + O2` | Decomposition | Direct electric current (>1.23 V), Pt electrodes |
| `rxn_easy_h2o2_decomposition` | Hydrogen Peroxide Decomposition | `2H2O2 -> 2H2O + O2` | Decomposition | Optional MnO₂ catalyst |
| `rxn_easy_co_oxidation` | Carbon Monoxide Oxidation | `2CO + O2 -> 2CO2` | Oxidation | Pt/Pd catalyst or ignition |

## Medium Reactions (7)

| ID | Reaction Name | Balanced Equation | Category | Catalyst / Key Conditions |
|---|---|---|---|---|
| `rxn_med_fischer_esterification` | Fischer Esterification | `CH3COOH + C2H5OH -> CH3COOC2H5 + H2O` | Esterification | Conc. H₂SO₄ catalyst, reflux (~78 °C) |
| `rxn_med_sn2_substitution` | SN2 Nucleophilic Substitution | `C2H5Br + OH- -> C2H5OH + Br-` | Substitution | Strong nucleophile (OH⁻), 50–60 °C |
| `rxn_med_ethanol_oxidation_ethanal` | Ethanol Oxidation to Ethanal | `2C2H5OH + O2 -> 2CH3CHO + 2H2O` | Oxidation | Controlled mild oxidation (Cu/Ag or PCC) |
| `rxn_med_ethanol_full_oxidation` | Ethanol Oxidation to Acetic Acid | `C2H5OH + O2 -> CH3COOH + H2O` | Oxidation | Strong acidic oxidant, reflux |
| `rxn_med_haber_bosch` | Haber–Bosch Ammonia Synthesis | `N2 + 3H2 -> 2NH3` | Synthesis | Fe catalyst, 400–500 °C, 150–250 atm |
| `rxn_med_ethanol_dehydration` | Ethanol Dehydration | `C2H5OH -> C2H4 + H2O` | Elimination | Conc. H₂SO₄ or Al₂O₃, 170 °C |
| `rxn_med_propene_hbr` | Hydrobromination of Propene | `C3H6 + HBr -> C3H7Br` | Addition | Markovnikov addition, room temp, no peroxides |

## Hard Reactions (3)

| ID | Reaction Name | Balanced Equation | Category | Catalyst / Key Conditions |
|---|---|---|---|---|
| `rxn_hard_diels_alder` | Diels–Alder Cycloaddition | `C5H6 + C4H2O3 -> C9H8O3` | Cycloaddition | Concerted [4+2], endo-selective, 0–25 °C |
| `rxn_hard_aldol_condensation` | Aldol Condensation (Acetaldehyde) | `2CH3CHO -> CH3CH=CHCHO + H2O` | Condensation | Dilute NaOH catalyst, heat dehydration |
| `rxn_hard_benzene_nitration` | Electrophilic Aromatic Substitution (Benzene Nitration) | `C6H6 + HNO3 -> C6H5NO2 + H2O` | Electrophilic Aromatic Substitution | Conc. H₂SO₄ catalyst, 50–55 °C |
