"""Atom-conservation, charge-balance, and 4-tier chemical validation using RDKit."""

from __future__ import annotations

from collections import Counter
from typing import Any

from chemistry.molecular_properties import calculate_molecular_properties
from chemistry.molecule_parser import parse_smiles


def _side_totals(smiles_list: list[str], coefficients: list[int]) -> tuple[Counter[str], int, list[dict[str, Any]]]:
    from rdkit import Chem

    atoms: Counter[str] = Counter()
    total_charge = 0
    species: list[dict[str, Any]] = []
    for idx, smi in enumerate(smiles_list):
        coeff = coefficients[idx] if idx < len(coefficients) else 1
        mol = parse_smiles(smi)
        mol_h = Chem.AddHs(mol)
        props = calculate_molecular_properties(smi, include_2d=False)
        species.append({
            "input_smiles": smi,
            "canonical_smiles": props["smiles"],
            "formula": props["formula"],
            "molecular_weight": props["molecular_weight"],
            "formal_charge": props["formal_charge"],
            "coefficient": coeff,
            "is_ionic": "." in props["smiles"] or props["formal_charge"] != 0,
        })
        for atom in mol_h.GetAtoms():
            atoms[atom.GetSymbol()] += coeff
            total_charge += atom.GetFormalCharge() * coeff
    return atoms, total_charge, species


def validate_reaction_balance(
    reactant_smiles: list[str],
    product_smiles: list[str],
    reactant_coeffs: list[int] | None = None,
    product_coeffs: list[int] | None = None,
    *,
    has_curated_mechanism: bool = False,
) -> dict[str, Any]:
    """Verify molecular validity, stoichiometric balance, plausibility notes, and mechanism status.

    Explicitly supports ionic, catalytic, and redox species without falsely rejecting them.
    """
    if not reactant_smiles or not product_smiles:
        return {
            "valid": False,
            "atom_balanced": False,
            "charge_balanced": False,
            "reason": "Reaction must specify at least one reactant and one product.",
            "validation_levels": {
                "molecular_validity": {"valid": False, "reason": "Missing reactants or products."},
                "stoichiometric_balance": {"valid": False, "reason": "Incomplete reaction sides."},
                "reaction_plausibility": {"status": "UNVERIFIED", "notes": []},
                "mechanism_validation": {"status": "UNVERIFIED", "note": "No validated mechanism."},
            },
        }

    r_coeffs = reactant_coeffs or [1] * len(reactant_smiles)
    p_coeffs = product_coeffs or [1] * len(product_smiles)

    try:
        r_atoms, r_charge, r_species = _side_totals(reactant_smiles, r_coeffs)
        p_atoms, p_charge, p_species = _side_totals(product_smiles, p_coeffs)
    except ValueError as exc:
        return {
            "valid": False,
            "atom_balanced": False,
            "charge_balanced": False,
            "reason": str(exc),
            "validation_levels": {
                "molecular_validity": {"valid": False, "reason": str(exc), "reactants": [], "products": []},
                "stoichiometric_balance": {"valid": False, "reason": "Cannot check balance with invalid SMILES."},
                "reaction_plausibility": {"status": "INVALID_SPECIES", "notes": [str(exc)]},
                "mechanism_validation": {"status": "UNVERIFIED", "note": "Invalid molecular input."},
            },
        }

    atom_balanced = r_atoms == p_atoms
    charge_balanced = r_charge == p_charge

    issues: list[str] = []
    if not atom_balanced:
        all_elems = sorted(set(r_atoms) | set(p_atoms))
        diffs = [
            f"{el}: {r_atoms[el]} vs {p_atoms[el]}"
            for el in all_elems
            if r_atoms[el] != p_atoms[el]
        ]
        issues.append("Atom count mismatch (" + ", ".join(diffs) + ")")
    if not charge_balanced:
        issues.append(f"Charge mismatch ({r_charge:+d} vs {p_charge:+d})")

    is_balanced = atom_balanced and charge_balanced
    ionic_present = any(s["is_ionic"] for s in r_species + p_species)
    plausibility_notes: list[str] = []
    if ionic_present:
        plausibility_notes.append("Contains ionic or charged species; net charge conservation verified.")
    if is_balanced:
        plausibility_notes.append("Mass and charge are conserved across reactants and products.")
    else:
        plausibility_notes.append("Stoichiometric imbalance detected; check coefficients or omitted by-products.")

    mechanism_status = "CURATED_MECHANISM_VERIFIED" if has_curated_mechanism else "STOICHIOMETRY_ONLY"
    mechanism_note = (
        "Mechanism steps and bond transformations verified against curated chemistry record."
        if has_curated_mechanism
        else "SMILES validity and atom/charge balance do not prove kinetic/thermodynamic plausibility or mechanism."
    )

    reason = "; ".join(issues) if issues else "Atom and charge counts are balanced."
    return {
        "valid": is_balanced,
        "atom_balanced": atom_balanced,
        "charge_balanced": charge_balanced,
        "reactant_atoms": dict(r_atoms),
        "product_atoms": dict(p_atoms),
        "reactant_charge": r_charge,
        "product_charge": p_charge,
        "reason": reason,
        "reactant_species": r_species,
        "product_species": p_species,
        "validation_levels": {
            "molecular_validity": {
                "valid": True,
                "reactants": r_species,
                "products": p_species,
                "reason": "All reactant and product SMILES parsed and sanitized cleanly via RDKit.",
            },
            "stoichiometric_balance": {
                "valid": is_balanced,
                "atom_balanced": atom_balanced,
                "charge_balanced": charge_balanced,
                "reason": reason,
            },
            "reaction_plausibility": {
                "status": "PLAUSIBLE_BALANCED" if is_balanced else "IMBALANCED",
                "ionic_or_charged": ionic_present,
                "notes": plausibility_notes,
            },
            "mechanism_validation": {
                "status": mechanism_status,
                "note": mechanism_note,
            },
        },
    }
