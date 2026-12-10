"""RDKit molecular property calculations and 2D structure coordinates."""

from __future__ import annotations

from typing import Any

from chemistry.molecule_parser import parse_smiles


def calculate_molecular_properties(smiles: str, *, include_2d: bool = False) -> dict[str, Any]:
    """Compute formula, molecular weight, charge, ring/donor/acceptor counts, and optional 2D coords."""
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdDepictor, rdMolDescriptors

    mol = parse_smiles(smiles)
    mol_h = Chem.AddHs(mol)
    canonical = Chem.MolToSmiles(mol, canonical=True)
    formula = rdMolDescriptors.CalcMolFormula(mol)
    exact_mass = round(float(Descriptors.ExactMolWt(mol)), 4)
    avg_mw = round(float(Descriptors.MolWt(mol)), 3)
    formal_charge = int(sum(atom.GetFormalCharge() for atom in mol.GetAtoms()))

    props: dict[str, Any] = {
        "smiles": canonical,
        "formula": formula,
        "molecular_weight": avg_mw,
        "exact_mass": exact_mass,
        "formal_charge": formal_charge,
        "heavy_atom_count": int(mol.GetNumHeavyAtoms()),
        "total_atom_count": int(mol_h.GetNumAtoms()),
        "bond_count": int(mol_h.GetNumBonds()),
        "ring_count": int(rdMolDescriptors.CalcNumRings(mol)),
        "hbd_count": int(rdMolDescriptors.CalcNumHBD(mol)),
        "hba_count": int(rdMolDescriptors.CalcNumHBA(mol)),
        "rotatable_bonds": int(rdMolDescriptors.CalcNumRotatableBonds(mol)),
    }

    if include_2d:
        mol_2d = Chem.Mol(mol)
        rdDepictor.Compute2DCoords(mol_2d)
        conf_2d = mol_2d.GetConformer()
        props["coords_2d"] = [
            {
                "id": f"a{atom.GetIdx()}",
                "symbol": atom.GetSymbol(),
                "x": round(float(conf_2d.GetAtomPosition(atom.GetIdx()).x), 3),
                "y": round(float(conf_2d.GetAtomPosition(atom.GetIdx()).y), 3),
            }
            for atom in mol_2d.GetAtoms()
        ]

    return props
