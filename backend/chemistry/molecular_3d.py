"""ETKDGv3 3D conformer generation, force-field optimization, and JSON export."""

from __future__ import annotations

import math
from typing import Any

from chemistry.molecule_parser import parse_smiles


ELEMENT_NAMES: dict[str, str] = {
    "H": "hydrogen",
    "O": "oxygen",
    "C": "carbon",
    "N": "nitrogen",
    "Na": "sodium",
    "Cl": "chlorine",
    "S": "sulfur",
    "P": "phosphorus",
    "F": "fluorine",
    "Br": "bromine",
    "I": "iodine",
    "K": "potassium",
    "Mg": "magnesium",
    "Ca": "calcium",
}


def _separate_ionic_fragments(mol_h, conf) -> None:
    """Arrange disconnected fragments (e.g. Na+ and Cl-) with clean non-overlapping spacing."""
    from rdkit import Chem
    from rdkit.Geometry import Point3D

    frags = Chem.GetMolFrags(mol_h, asMols=False)
    if len(frags) <= 1:
        return

    spacing = 2.6
    total = len(frags)
    for frag_idx, atom_indices in enumerate(frags):
        xs = [conf.GetAtomPosition(i).x for i in atom_indices]
        ys = [conf.GetAtomPosition(i).y for i in atom_indices]
        zs = [conf.GetAtomPosition(i).z for i in atom_indices]
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
        cz = sum(zs) / len(zs)
        target_x = (frag_idx - (total - 1) / 2.0) * spacing
        for i in atom_indices:
            pos = conf.GetAtomPosition(i)
            conf.SetAtomPosition(
                i,
                Point3D(
                    pos.x - cx + target_x,
                    pos.y - cy,
                    pos.z - cz,
                ),
            )


def generate_3d_conformer(smiles: str):
    """Generate and optimize a 3D conformer using RDKit ETKDGv3 + UFF/MMFF94.

    Returns (mol_with_hydrogens, optimization_method).
    Raises ValueError if SMILES is invalid or 3D embedding fails.
    """
    from rdkit import Chem
    from rdkit.Chem import AllChem

    mol = parse_smiles(smiles)
    mol_h = Chem.AddHs(mol)

    params = AllChem.ETKDGv3()
    params.randomSeed = 0xC0FFEE
    embed_status = AllChem.EmbedMolecule(mol_h, params)
    if embed_status != 0:
        fallback_params = AllChem.ETKDGv3()
        fallback_params.randomSeed = 0xC0FFEE
        fallback_params.useRandomCoords = True
        embed_status = AllChem.EmbedMolecule(mol_h, fallback_params)
        if embed_status != 0:
            raise ValueError(f"ETKDG 3D conformer embedding failed for SMILES: '{smiles}'.")

    opt_method = "ETKDGv3"
    try:
        if AllChem.MMFFHasAllMoleculeParams(mol_h):
            AllChem.MMFFOptimizeMolecule(mol_h, maxIters=250)
            opt_method = "ETKDGv3 + MMFF94"
        elif AllChem.UFFHasAllMoleculeParams(mol_h):
            AllChem.UFFOptimizeMolecule(mol_h, maxIters=250)
            opt_method = "ETKDGv3 + UFF"
    except Exception:
        # Preserve valid embedded conformer even if force-field refinement skips.
        pass

    conf = mol_h.GetConformer()
    _separate_ionic_fragments(mol_h, conf)

    # Center the conformer at the origin for consistent 3D camera framing.
    from rdkit.Geometry import Point3D

    count = mol_h.GetNumAtoms()
    if count > 0:
        xs = [conf.GetAtomPosition(i).x for i in range(count)]
        ys = [conf.GetAtomPosition(i).y for i in range(count)]
        zs = [conf.GetAtomPosition(i).z for i in range(count)]
        cx, cy, cz = sum(xs) / count, sum(ys) / count, sum(zs) / count
        for i in range(count):
            p = conf.GetAtomPosition(i)
            conf.SetAtomPosition(i, Point3D(p.x - cx, p.y - cy, p.z - cz))

    return mol_h, opt_method


def smiles_to_2d_svg(smiles: str, width: int = 240, height: int = 160) -> str | None:
    """Render a clean 2D skeletal chemical structure SVG using RDKit."""
    try:
        from rdkit import Chem
        from rdkit.Chem import rdDepictor
        from rdkit.Chem.Draw import rdMolDraw2D

        mol = parse_smiles(smiles)
        mol_2d = Chem.Mol(mol)
        rdDepictor.Compute2DCoords(mol_2d)
        drawer = rdMolDraw2D.MolDraw2DSVG(width, height)
        opts = drawer.drawOptions()
        opts.bondLineWidth = 2.0
        opts.padding = 0.14
        opts.addStereoAnnotation = True
        drawer.DrawMolecule(mol_2d)
        drawer.FinishDrawing()
        svg = drawer.GetDrawingText()
        if svg.startswith("<?xml"):
            svg = svg.split("?>", 1)[-1].lstrip()
        return svg
    except Exception:
        return None


def molecule_to_3d_record(
    smiles: str,
    name: str | None = None,
    index: int = 0,
    coefficient: int = 1,
) -> dict[str, Any]:
    """Convert SMILES into a complete 3D molecular JSON record."""
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdDepictor, rdMolDescriptors

    mol = parse_smiles(smiles)
    canonical = Chem.MolToSmiles(mol, canonical=True)
    formula_plain = rdMolDescriptors.CalcMolFormula(mol)
    exact_mw = round(float(Descriptors.ExactMolWt(mol)), 3)

    mol_h, opt_method = generate_3d_conformer(canonical)
    conf = mol_h.GetConformer()

    # Also compute 2D depiction coordinates for optional 2D inspection.
    mol_2d = Chem.Mol(mol)
    rdDepictor.Compute2DCoords(mol_2d)
    conf_2d = mol_2d.GetConformer()
    coords_2d = [
        [
            round(float(conf_2d.GetAtomPosition(i).x), 3),
            round(float(conf_2d.GetAtomPosition(i).y), 3),
        ]
        for i in range(mol_2d.GetNumAtoms())
    ]

    atoms: list[dict[str, Any]] = []
    for atom in mol_h.GetAtoms():
        symbol = atom.GetSymbol()
        pos = conf.GetAtomPosition(atom.GetIdx())
        atoms.append({
            "id": f"a{atom.GetIdx()}",
            "idx": int(atom.GetIdx()),
            "symbol": symbol,
            "element": ELEMENT_NAMES.get(symbol, symbol.lower()),
            "atomic_num": int(atom.GetAtomicNum()),
            "formal_charge": int(atom.GetFormalCharge()),
            "position": [round(float(pos.x), 3), round(float(pos.y), 3), round(float(pos.z), 3)],
        })

    bonds: list[dict[str, Any]] = []
    for bond in mol_h.GetBonds():
        bonds.append({
            "from": f"a{bond.GetBeginAtomIdx()}",
            "to": f"a{bond.GetEndAtomIdx()}",
            "order": float(bond.GetBondTypeAsDouble()),
            "type": str(bond.GetBondType()),
            "is_aromatic": bool(bond.GetIsAromatic()),
        })

    # Detect ionic pairs (disconnected oppositely charged fragments) so the 3D
    # viewer can optionally display electrostatic interactions for salts/bases.
    frags = Chem.GetMolFrags(mol_h, asMols=False)
    ionic_interactions: list[dict[str, Any]] = []
    if len(frags) > 1:
        pos_anchors: list[int] = []
        neg_anchors: list[int] = []
        for frag in frags:
            charge = sum(mol_h.GetAtomWithIdx(i).GetFormalCharge() for i in frag)
            anchor = next(
                (i for i in frag if mol_h.GetAtomWithIdx(i).GetFormalCharge() != 0),
                frag[0],
            )
            if charge > 0:
                pos_anchors.append(anchor)
            elif charge < 0:
                neg_anchors.append(anchor)
        for p_idx in pos_anchors:
            for n_idx in neg_anchors:
                ionic_interactions.append({
                    "from": f"a{p_idx}",
                    "to": f"a{n_idx}",
                    "type": "IONIC",
                })

    formula = rdMolDescriptors.CalcMolFormula(mol_h)
    svg_2d = smiles_to_2d_svg(canonical)
    return {
        "id": f"mol-{index}-{formula.lower()}",
        "name": name or formula_plain,
        "formula": formula,
        "smiles": canonical,
        "molecular_weight": exact_mw,
        "coefficient": coefficient,
        "conformer_method": opt_method,
        "is_ionic": len(frags) > 1 or any(a["formal_charge"] != 0 for a in atoms),
        "atoms": atoms,
        "bonds": bonds,
        "ionic_interactions": ionic_interactions,
        "coords_2d": coords_2d,
        "svg_2d": svg_2d,
    }
