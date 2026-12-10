# ChemVision AI — Chemistry Validation Architecture

Implemented in `backend/chemistry/reaction_validator.py`, `backend/chemistry/smiles_validator.py`, `backend/chemistry/molecule_parser.py`, `backend/chemistry/molecular_properties.py`, and `backend/chemistry/bond_analyzer.py` using **RDKit 2024.9.4**.

## 1. Four-Level Validation Distinction

A successful SMILES parse alone does not prove a reaction is chemically valid or balanced. `validate_reaction_balance()` evaluates and reports four distinct levels:

1. **Molecular Validity (`validation_levels.molecular_validity`)**
   - Parses and sanitizes every reactant and product SMILES via `Chem.MolFromSmiles`.
   - Computes canonical SMILES, molecular formula (`CalcMolFormula`), average molecular weight (`MolWt`), formal charge, and ionic/mixture flag (`"." in smiles or formal_charge != 0`).
   - Invalid SMILES immediately returns `valid: false` with a clear reason.

2. **Stoichiometric Balance (`validation_levels.stoichiometric_balance`)**
   - Expands implicit hydrogens (`Chem.AddHs`) and multiplies atom counts and formal charges by stoichiometric coefficients on both sides.
   - Verifies element-by-element atom conservation (`reactant_atoms == product_atoms`) and net formal charge conservation (`reactant_charge == product_charge`).
   - Reports exact element mismatches (e.g. `H: 2 vs 4`) or charge mismatches when unbalanced.

3. **Reaction Plausibility (`validation_levels.reaction_plausibility`)**
   - Explicitly supports **ionic** (e.g., `HCl + NaOH -> NaCl + H2O`, `C2H5Br + OH- -> C2H5OH + Br-`), **catalytic** (e.g., `C2H4 + H2 -> C2H6`, `N2 + 3H2 -> 2NH3`), and **redox** (e.g., `2H2 + O2 -> 2H2O`, `2C2H5OH + O2 -> 2CH3CHO + 2H2O`) reactions without false rejection.
   - Notes when ionic/charged species are present and distinguishes balanced vs imbalanced inputs.

4. **Mechanism Validation (`validation_levels.mechanism_validation`)**
   - `CURATED_MECHANISM_VERIFIED`: Reaction matched against the curated 17-reaction knowledge base with verified mechanism steps, bond transformations, reagents, catalysts, and literature references.
   - `STOICHIOMETRY_ONLY`: Valid custom SMILES reaction that passes atom and charge balance; ChemVision explicitly clarifies that stoichiometry alone does not prove kinetic/thermodynamic feasibility or mechanism.

## 2. Endpoint Usage

- `POST /api/reaction/validate` accepts either `{ "reactant_smiles": [...], "product_smiles": [...], "reactant_coefficients": [...], "product_coefficients": [...] }` or `{ "equation": "..." }`, returning both top-level compatibility fields and `validation_levels`.
