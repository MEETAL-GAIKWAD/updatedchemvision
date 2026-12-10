"""SMILES validation and canonicalization using RDKit."""

from __future__ import annotations

from typing import Any


def validate_smiles_string(smiles: str) -> dict[str, Any]:
    """Validate a SMILES string and return canonical SMILES metadata.

    Raises ValueError with an explicit reason if RDKit is missing or the SMILES
    string cannot be parsed or sanitized.
    """
    raw = (smiles or "").strip()
    if not raw:
        raise ValueError("SMILES string cannot be empty.")

    try:
        from rdkit import Chem
    except Exception as exc:
        raise ValueError("RDKit is required for SMILES validation.") from exc

    mol = Chem.MolFromSmiles(raw)
    if mol is None:
        raise ValueError(f"Invalid SMILES structure: '{raw}'.")

    canonical = Chem.MolToSmiles(mol, canonical=True)
    isomeric = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
    fragments = [Chem.MolToSmiles(frag, canonical=True) for frag in Chem.GetMolFrags(mol, asMols=True)]

    return {
        "valid": True,
        "input_smiles": raw,
        "canonical_smiles": canonical,
        "isomeric_smiles": isomeric,
        "fragment_count": len(fragments),
        "fragments": fragments,
        "is_ionic_or_mixture": len(fragments) > 1 or any(atom.GetFormalCharge() != 0 for atom in mol.GetAtoms()),
    }
