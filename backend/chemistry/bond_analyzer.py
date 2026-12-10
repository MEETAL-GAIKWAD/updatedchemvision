"""Generic reaction bond-transformation analyzer and educational mechanism templates."""

from __future__ import annotations

from collections import Counter
from typing import Any

from chemistry.molecule_parser import parse_smiles


def _bond_signature(mol_h) -> Counter[tuple[str, str, float]]:
    """Count (min_elem, max_elem, bond_order) signatures including explicit Hs."""
    counts: Counter[tuple[str, str, float]] = Counter()
    for bond in mol_h.GetBonds():
        a = bond.GetBeginAtom().GetSymbol()
        b = bond.GetEndAtom().GetSymbol()
        pair = (a, b) if a <= b else (b, a)
        order = round(float(bond.GetBondTypeAsDouble()), 2)
        counts[(pair[0], pair[1], order)] += 1
    return counts


def _summarize_side(smiles_list: list[str], coefficients: list[int]) -> dict[str, Any]:
    from rdkit import Chem

    total_bonds: Counter[tuple[str, str, float]] = Counter()
    atom_counts: Counter[str] = Counter()
    species_summary: list[dict[str, Any]] = []

    for idx, smi in enumerate(smiles_list):
        coeff = coefficients[idx] if idx < len(coefficients) else 1
        mol = parse_smiles(smi)
        mol_h = Chem.AddHs(mol)
        sig = _bond_signature(mol_h)
        for key, cnt in sig.items():
            total_bonds[key] += cnt * coeff
        for atom in mol_h.GetAtoms():
            atom_counts[atom.GetSymbol()] += coeff
        species_summary.append({
            "smiles": Chem.MolToSmiles(mol, canonical=True),
            "coefficient": coeff,
            "heavy_atoms": int(mol.GetNumHeavyAtoms()),
            "total_atoms": int(mol_h.GetNumAtoms()),
            "bond_count": int(mol_h.GetNumBonds()),
        })

    return {
        "bonds": total_bonds,
        "atoms": dict(atom_counts),
        "species": species_summary,
    }


def _format_bond_label(elem_a: str, elem_b: str, order: float) -> str:
    sym = "=" if order >= 2.0 and order < 2.5 else ("≡" if order >= 2.5 else ("~" if 1.0 < order < 2.0 else "–"))
    return f"{elem_a}{sym}{elem_b}"


_CATEGORY_MECHANISM_TEMPLATES: dict[str, list[dict[str, str]]] = {
    "hydrogenation": [
        {"stage": "Reactants", "title": "Substrate & H₂ adsorption", "description": "Alkene and H₂ approach the metal catalyst surface."},
        {"stage": "Transition", "title": "π-bond activation", "description": "The C=C π bond and H–H σ bond weaken synchronously."},
        {"stage": "Formation", "title": "C–H bond formation", "description": "Two new C–H σ bonds form across the carbon atoms."},
        {"stage": "Products", "title": "Saturated product release", "description": "The resulting alkane detaches from the catalyst surface."},
    ],
    "esterification": [
        {"stage": "Reactants", "title": "Acid & alcohol association", "description": "Carboxylic acid carbonyl oxygen is protonated by the acid catalyst."},
        {"stage": "Transition", "title": "Nucleophilic attack", "description": "Alcohol oxygen attacks the activated carbonyl carbon to form a tetrahedral intermediate."},
        {"stage": "Formation", "title": "Water elimination & C–O coupling", "description": "Proton transfer and elimination of H₂O reform the C=O ester group."},
        {"stage": "Products", "title": "Ester & water produced", "description": "Ethyl acetate and water reach equilibrium."},
    ],
    "substitution": [
        {"stage": "Reactants", "title": "Nucleophile approaches electrophile", "description": "The nucleophile approaches the α-carbon opposite the leaving group (backside trajectory)."},
        {"stage": "Transition", "title": "Concerted pentacoordinate state", "description": "The new C–O bond forms simultaneously as the C–Br bond breaks."},
        {"stage": "Formation", "title": "Leaving group departure", "description": "The bromide ion departs, leaving inverted stereochemical geometry."},
        {"stage": "Products", "title": "Substituted product", "description": "Ethanol and bromide ion are formed."},
    ],
    "oxidation": [
        {"stage": "Reactants", "title": "Alcohol activation", "description": "The alcohol hydroxyl group interacts with the oxidizing agent."},
        {"stage": "Transition", "title": "α-C–H and O–H cleavage", "description": "Hydride/proton equivalents are removed from the α-carbon and oxygen."},
        {"stage": "Formation", "title": "Carbonyl C=O formation", "description": "The C–O single bond converts into a C=O double bond."},
        {"stage": "Products", "title": "Oxidized product", "description": "The aldehyde (or carboxylic acid) and reduced by-product remain."},
    ],
    "cycloaddition": [
        {"stage": "Reactants", "title": "Diene and dienophile alignment", "description": "Conjugated diene (s-cis) and electron-poor dienophile align in parallel planes."},
        {"stage": "Transition", "title": "Pericyclic [4+2] reorganization", "description": "Six π electrons redistribute in a concerted cyclic transition state."},
        {"stage": "Formation", "title": "Two new C–C σ bonds", "description": "Two new C–C σ bonds and one shifted C=C π bond form simultaneously."},
        {"stage": "Products", "title": "Bicyclic adduct", "description": "The strained bicyclic cycloadduct is obtained."},
    ],
    "condensation": [
        {"stage": "Reactants", "title": "Enol/enolate generation", "description": "Base or acid generates a nucleophilic α-carbon species from the carbonyl compound."},
        {"stage": "Transition", "title": "Nucleophilic addition", "description": "The α-carbon attacks a second carbonyl carbon, forming a new C–C bond."},
        {"stage": "Formation", "title": "Dehydration step", "description": "Loss of H₂O across the α–β carbons generates a conjugated C=C double bond."},
        {"stage": "Products", "title": "α,β-Unsaturated carbonyl", "description": "The condensation product and water are formed."},
    ],
    "electrophilic aromatic substitution": [
        {"stage": "Reactants", "title": "Electrophile generation", "description": "Acid catalyst activates the reagent to produce a strong electrophile (e.g., NO₂⁺)."},
        {"stage": "Transition", "title": "Arenium ion (σ-complex)", "description": "Aromatic π electrons form a C–N bond, temporarily disrupting aromaticity."},
        {"stage": "Formation", "title": "Deprotonation restores aromaticity", "description": "Loss of H⁺ from the sp³ carbon restores the stable aromatic ring."},
        {"stage": "Products", "title": "Substituted arene & H₂O", "description": "Nitrobenzene and water are formed."},
    ],
    "combustion": [
        {"stage": "Reactants", "title": "Fuel and O₂ mixing", "description": "Fuel molecules and molecular oxygen mix with ignition energy."},
        {"stage": "Transition", "title": "Bond dissociation", "description": "Initial H–H / C–H and O=O bonds cleave at elevated temperature."},
        {"stage": "Formation", "title": "Exothermic bond formation", "description": "Strong O–H (and C=O) bonds form, releasing heat."},
        {"stage": "Products", "title": "Oxidized products", "description": "Stable oxides (H₂O and/or CO₂) are produced."},
    ],
    "neutralization": [
        {"stage": "Reactants", "title": "Acid & base dissociation", "description": "Aqueous HCl and NaOH exist as solvated H⁺, Cl⁻, Na⁺, and OH⁻ ions."},
        {"stage": "Transition", "title": "Proton transfer", "description": "Hydronium/proton transfers rapidly to hydroxide (OH⁻)."},
        {"stage": "Formation", "title": "O–H bond formation", "description": "A covalent O–H bond forms to yield neutral H₂O."},
        {"stage": "Products", "title": "Salt & water", "description": "Water forms while Na⁺ and Cl⁻ remain as counterions (NaCl)."},
    ],
    "elimination": [
        {"stage": "Reactants", "title": "Substrate activation", "description": "Alcohol hydroxyl is protonated or leaving group is activated by acid/heat."},
        {"stage": "Transition", "title": "C–O and β-C–H cleavage", "description": "Water departs while a β-proton is removed."},
        {"stage": "Formation", "title": "Alkene π-bond formation", "description": "A C=C double bond forms between the α and β carbons."},
        {"stage": "Products", "title": "Alkene & water", "description": "Ethene and water are produced."},
    ],
    "addition": [
        {"stage": "Reactants", "title": "Alkene & reagent approach", "description": "The electron-rich π bond interacts with the polar reagent."},
        {"stage": "Transition", "title": "Electrophilic intermediate", "description": "Protonation or π-complexation forms the more stable carbocation site."},
        {"stage": "Formation", "title": "Nucleophile capture", "description": "The counterion forms a new σ bond at the electrophilic carbon."},
        {"stage": "Products", "title": "Addition product", "description": "The saturated functionalized product is formed."},
    ],
    "decomposition": [
        {"stage": "Reactants", "title": "Input energy or catalyst", "description": "Reactant molecules receive electrical or catalytic activation."},
        {"stage": "Transition", "title": "Bond cleavage", "description": "O–H or O–O bonds break across multiple reactant equivalents."},
        {"stage": "Formation", "title": "Diatomic recombination", "description": "H–H and O=O bonds form as gaseous products."},
        {"stage": "Products", "title": "Decomposition products", "description": "Smaller stable molecules are released."},
    ],
    "synthesis": [
        {"stage": "Reactants", "title": "Catalytic surface binding", "description": "Gaseous reactants adsorb and dissociate on the catalyst surface."},
        {"stage": "Transition", "title": "Surface hydrogenation", "description": "Stepwise addition of surface atoms builds the product."},
        {"stage": "Formation", "title": "Product bond completion", "description": "Final bonds complete before desorption."},
        {"stage": "Products", "title": "Synthesized product", "description": "The target molecule desorbs into the gas phase."},
    ],
    "reduction": [
        {"stage": "Reactants", "title": "Substrate & reducing agent", "description": "The oxidized functional group encounters the reducing donor."},
        {"stage": "Transition", "title": "Hydride / electron transfer", "description": "Electron density transfers to the electrophilic atom."},
        {"stage": "Formation", "title": "Reduced bond formation", "description": "New C–H or X–H bonds replace multiple or oxidized bonds."},
        {"stage": "Products", "title": "Reduced product", "description": "The lower-oxidation-state product is obtained."},
    ],
}


def _match_template(reaction_type: str | None) -> list[dict[str, str]]:
    rtype = (reaction_type or "").lower()
    for key, steps in _CATEGORY_MECHANISM_TEMPLATES.items():
        if key in rtype:
            return steps
    return [
        {"stage": "Reactants", "title": "Reactant alignment", "description": "Validated reactant molecules prepare for interaction."},
        {"stage": "Transition", "title": "Bond reorganization", "description": "Educational stage depicting reactant bond weakening."},
        {"stage": "Formation", "title": "New bond formation", "description": "Product connectivity emerges from the transformed bonds."},
        {"stage": "Products", "title": "Product state", "description": "Validated product molecules are formed."},
    ]


def analyze_reaction_bonds(
    reactant_smiles: list[str],
    product_smiles: list[str],
    reactant_coeffs: list[int] | None = None,
    product_coeffs: list[int] | None = None,
    reaction_type: str | None = None,
    curated_bond_changes: dict[str, Any] | None = None,
    curated_mechanism_steps: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compare reactant and product molecular graphs to report bond transformations.

    Combines RDKit stoichiometry-aware bond-order signature diffing with curated
    reaction-specific bond highlights (where atom-level educational mapping is known).
    """
    r_coeffs = reactant_coeffs or [1] * len(reactant_smiles)
    p_coeffs = product_coeffs or [1] * len(product_smiles)

    r_summary = _summarize_side(reactant_smiles, r_coeffs)
    p_summary = _summarize_side(product_smiles, p_coeffs)

    r_bonds: Counter[tuple[str, str, float]] = r_summary["bonds"]
    p_bonds: Counter[tuple[str, str, float]] = p_summary["bonds"]

    diff_removed = r_bonds - p_bonds
    diff_added = p_bonds - r_bonds

    broken_bonds: list[dict[str, Any]] = []
    formed_bonds: list[dict[str, Any]] = []
    changed_bond_orders: list[dict[str, Any]] = []

    # Pair matching element pairs whose bond orders changed (e.g. C=C -> C-C or C-O -> C=O)
    removed_by_pair: dict[tuple[str, str], list[float]] = {}
    for (a, b, order), count in diff_removed.items():
        removed_by_pair.setdefault((a, b), []).extend([order] * count)

    added_by_pair: dict[tuple[str, str], list[float]] = {}
    for (a, b, order), count in diff_added.items():
        added_by_pair.setdefault((a, b), []).extend([order] * count)

    for pair in sorted(set(removed_by_pair) | set(added_by_pair)):
        rem_orders = sorted(removed_by_pair.get(pair, []), reverse=True)
        add_orders = sorted(added_by_pair.get(pair, []), reverse=True)
        pair_matches = min(len(rem_orders), len(add_orders))
        for i in range(pair_matches):
            old_o, new_o = rem_orders[i], add_orders[i]
            if old_o != new_o:
                changed_bond_orders.append({
                    "bond": f"{pair[0]}–{pair[1]}",
                    "from_element": pair[0],
                    "to_element": pair[1],
                    "old_order": old_o,
                    "new_order": new_o,
                    "description": f"{_format_bond_label(pair[0], pair[1], old_o)} changes to {_format_bond_label(pair[0], pair[1], new_o)}",
                })
        for old_o in rem_orders[pair_matches:]:
            broken_bonds.append({
                "bond": _format_bond_label(pair[0], pair[1], old_o),
                "from_element": pair[0],
                "to_element": pair[1],
                "order": old_o,
                "description": f"Cleavage of {_format_bond_label(pair[0], pair[1], old_o)} bond",
            })
        for new_o in add_orders[pair_matches:]:
            formed_bonds.append({
                "bond": _format_bond_label(pair[0], pair[1], new_o),
                "from_element": pair[0],
                "to_element": pair[1],
                "order": new_o,
                "description": f"Formation of {_format_bond_label(pair[0], pair[1], new_o)} bond",
            })

    if curated_bond_changes:
        broken_bonds = curated_bond_changes.get("broken_bonds", broken_bonds)
        formed_bonds = curated_bond_changes.get("formed_bonds", formed_bonds)
        changed_bond_orders = curated_bond_changes.get("changed_bond_orders", changed_bond_orders)
        participating_atoms = curated_bond_changes.get("participating_atoms", [])
    else:
        elems = sorted({
            *(b["from_element"] for b in broken_bonds + formed_bonds + changed_bond_orders),
            *(b["to_element"] for b in broken_bonds + formed_bonds + changed_bond_orders),
        })
        participating_atoms = [{"element": e, "role": "reactive center"} for e in elems]

    mechanism_steps = curated_mechanism_steps or _match_template(reaction_type)

    return {
        "broken_bonds": broken_bonds,
        "formed_bonds": formed_bonds,
        "changed_bond_orders": changed_bond_orders,
        "participating_atoms": participating_atoms,
        "reactant_structures": r_summary["species"],
        "product_structures": p_summary["species"],
        "mechanism_steps": mechanism_steps,
        "trajectory_disclaimer": (
            "Educational transformation analysis from RDKit connectivity comparison; "
            "interpolation is not a quantum-mechanical or molecular-dynamics trajectory."
        ),
    }
