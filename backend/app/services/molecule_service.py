"""
Molecule service for ChemVision AI.

Delegates RDKit SMILES validation, ETKDGv3 3D conformer generation, force-field
optimization, and bond transformation analysis to the `chemistry` package while
preserving the existing API payload structure expected by the frontend and tests.
"""

from __future__ import annotations

import math
from typing import Any

from chemistry.bond_analyzer import analyze_reaction_bonds
from chemistry.molecular_3d import ELEMENT_NAMES, molecule_to_3d_record
from chemistry.molecular_properties import calculate_molecular_properties
from chemistry.smiles_validator import validate_smiles_string


def molecule_from_smiles(
    smiles: str,
    name: str | None = None,
    index: int = 0,
    coefficient: int = 1,
) -> dict[str, Any] | None:
    """Return a complete RDKit 3D molecule record for the given SMILES, or None on failure."""
    try:
        record = molecule_to_3d_record(smiles, name=name, index=index, coefficient=coefficient)
        # Preserve original input SMILES in `smiles` when callers compare against
        # registry strings, while also exposing canonical_smiles.
        record["canonical_smiles"] = record["smiles"]
        record["smiles"] = smiles
        return record
    except Exception:
        return None


def build_visualization_data(reaction: dict[str, Any]) -> dict[str, Any]:
    """Build the full visualization_data dict from a curated or resolved reaction entry."""
    smiles = reaction.get("smiles") or {}
    reactant_names = reaction.get("reactants") or []
    product_names = reaction.get("products") or []
    coefficients = reaction.get("coefficients") or {}
    r_coeff = coefficients.get("reactants", [])
    p_coeff = coefficients.get("products", [])
    r_smiles = smiles.get("reactants", [])
    p_smiles = smiles.get("products", [])

    reactants: list[dict[str, Any]] = []
    errors: list[str] = []
    for idx, smile in enumerate(r_smiles):
        name = reactant_names[idx] if idx < len(reactant_names) else None
        coeff = r_coeff[idx] if idx < len(r_coeff) else 1
        try:
            mol = molecule_to_3d_record(smile, name=name, index=idx, coefficient=coeff)
            mol["canonical_smiles"] = mol["smiles"]
            mol["smiles"] = smile
            reactants.append(mol)
        except Exception as exc:
            errors.append(f"Reactant '{name or smile}': {exc}")

    products: list[dict[str, Any]] = []
    for idx, smile in enumerate(p_smiles):
        name = product_names[idx] if idx < len(product_names) else None
        coeff = p_coeff[idx] if idx < len(p_coeff) else 1
        try:
            mol = molecule_to_3d_record(smile, name=name, index=idx + 20, coefficient=coeff)
            mol["canonical_smiles"] = mol["smiles"]
            mol["smiles"] = smile
            products.append(mol)
        except Exception as exc:
            errors.append(f"Product '{name or smile}': {exc}")

    expected_count = len(r_smiles) + len(p_smiles)
    complete = len(reactants) + len(products) == expected_count and expected_count > 0

    bond_changes = reaction.get("bond_changes")
    mechanism_steps = reaction.get("mechanism_steps")
    if complete:
        try:
            transformation = analyze_reaction_bonds(
                reactant_smiles=r_smiles,
                product_smiles=p_smiles,
                reactant_coeffs=r_coeff or None,
                product_coeffs=p_coeff or None,
                reaction_type=reaction.get("reaction_type"),
                curated_bond_changes=bond_changes,
                curated_mechanism_steps=mechanism_steps,
            )
        except Exception:
            transformation = {
                "broken_bonds": [],
                "formed_bonds": [],
                "changed_bond_orders": [],
                "participating_atoms": [],
                "mechanism_steps": mechanism_steps or [],
            }
    else:
        transformation = {
            "broken_bonds": [],
            "formed_bonds": [],
            "changed_bond_orders": [],
            "participating_atoms": [],
            "mechanism_steps": mechanism_steps or [],
        }

    return {
        "engine": "rdkit" if complete else "unavailable",
        "errors": errors,
        "molecules": {
            "reactants": reactants,
            "products": products,
        },
        "bond_changes": {
            "broken_bonds": transformation.get("broken_bonds", []),
            "formed_bonds": transformation.get("formed_bonds", []),
            "changed_bond_orders": transformation.get("changed_bond_orders", []),
            "participating_atoms": transformation.get("participating_atoms", []),
        },
        "mechanism_steps": transformation.get("mechanism_steps", []),
        "layout": {
            "note": (
                "Educational ball-and-stick 3D view generated via RDKit ETKDGv3. "
                "Reaction stage animation depicts structural states, not molecular dynamics."
            ),
            "reactantSpread": max(2.2, math.sqrt(max(len(reactants), 1)) * 1.8),
            "productSpread": max(1.8, math.sqrt(max(len(products), 1)) * 1.6),
        },
    }


def molecule_payload_from_smiles(smiles: str, name: str | None = None) -> dict[str, Any]:
    """Validate a SMILES string and return metadata plus ETKDGv3 3-D visualization data."""
    validated = validate_smiles_string(smiles)
    canonical = validated["canonical_smiles"]
    props = calculate_molecular_properties(canonical, include_2d=True)
    display_name = name.strip() if name and name.strip() else "Unknown or unverified compound"
    try:
        molecule = molecule_to_3d_record(canonical, name=display_name, index=0, coefficient=1)
    except Exception as exc:
        raise ValueError("Could not generate 3-D coordinates for this molecule.") from exc

    return {
        "name": display_name,
        "smiles": canonical,
        "formula": props["formula"],
        "molecular_weight": props["molecular_weight"],
        "properties": props,
        "visualization_data": {
            "engine": "rdkit",
            "molecules": {"reactants": [molecule], "products": []},
            "layout": {
                "note": "Validated standalone molecule generated from RDKit ETKDGv3.",
                "reactantSpread": 2.2,
                "productSpread": 1.8,
            },
        },
    }
