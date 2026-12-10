"""Molecular parsing helpers backed by RDKit."""

from __future__ import annotations

from typing import Any


def parse_smiles(smiles: str, *, sanitize: bool = True):
    """Parse a SMILES string into an RDKit Mol object, raising ValueError on failure."""
    raw = (smiles or "").strip()
    if not raw:
        raise ValueError("Empty SMILES string.")

    try:
        from rdkit import Chem
    except Exception as exc:
        raise ValueError("RDKit is required for molecular parsing.") from exc

    mol = Chem.MolFromSmiles(raw, sanitize=sanitize)
    if mol is None:
        raise ValueError(f"Could not parse SMILES: '{raw}'.")
    return mol


def parse_species_list(species_smiles: list[str]) -> list[dict[str, Any]]:
    """Parse a list of SMILES strings into validated RDKit Mol records."""
    parsed: list[dict[str, Any]] = []
    for index, smi in enumerate(species_smiles):
        mol = parse_smiles(smi)
        from rdkit import Chem

        parsed.append({
            "index": index,
            "input_smiles": smi,
            "canonical_smiles": Chem.MolToSmiles(mol, canonical=True),
            "mol": mol,
        })
    return parsed
