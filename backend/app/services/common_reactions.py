"""
Curated, scientifically validated reaction knowledge base for ChemVision AI.

Contains 17 verified reactions across three academic demonstration difficulty
tiers (easy, medium, hard). Every reaction includes balanced stoichiometry,
RDKit-verified SMILES, reagents, catalysts, solvents, conditions, bond
transformation metadata, educational mechanism steps, and references.
"""

from __future__ import annotations

from typing import Any


COMMON_REACTIONS: list[dict[str, Any]] = [
    {
        "reaction_id": "rxn_easy_methane_combustion",
        "key": "methane combustion ch4 o2 co2 h2o natural gas",
        "aliases": ["methane", "ch4", "natural_gas", "combustion_methane", "methane_combustion"],
        "reaction_name": "Methane Combustion",
        "difficulty": "easy",
        "equation": "CH4 + 2O2 -> CO2 + 2H2O",
        "reaction_type": "Combustion",
        "reaction_category": "Combustion",
        "summary": (
            "Methane burns completely in oxygen to produce carbon dioxide and water, "
            "releasing thermal energy."
        ),
        "mechanism": (
            "Simplified educational summary: At ignition temperature, C–H bonds in methane and O=O bonds "
            "in oxygen cleave through radical chain steps, forming C=O bonds in CO₂ and O–H bonds in H₂O."
        ),
        "reactants": ["Methane", "Oxygen"],
        "products": ["Carbon Dioxide", "Water"],
        "reagents": ["Oxygen gas (O₂)"],
        "catalysts": [],
        "catalyst": None,
        "solvents": ["Gas phase"],
        "conditions": ["Ignition source", "Excess oxygen", "Exothermic"],
        "temperature": "Ignition (>540 °C autoignition)",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1, 2], "products": [1, 2]},
        "smiles": {"reactants": ["C", "O=O"], "products": ["O=C=O", "O"]},
        "safety_notes": (
            "Methane is highly flammable and forms explosive mixtures with air. "
            "Keep away from open flames outside controlled laboratory setups."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "C–H (×4)", "from_element": "C", "to_element": "H", "order": 1.0, "description": "Four C–H single bonds in CH₄ cleave."},
                {"bond": "O=O (×2)", "from_element": "O", "to_element": "O", "order": 2.0, "description": "Two O=O double bonds in O₂ cleave."},
            ],
            "formed_bonds": [
                {"bond": "C=O (×2)", "from_element": "C", "to_element": "O", "order": 2.0, "description": "Two C=O double bonds form in CO₂."},
                {"bond": "O–H (×4)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Four O–H single bonds form across two H₂O molecules."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "C", "role": "Fuel carbon oxidized from -4 to +4"},
                {"element": "O", "role": "Oxidant reduced from 0 to -2"},
                {"element": "H", "role": "Transferred to form H₂O"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Methane & oxygen mixture", "description": "One CH₄ and two O₂ molecules are present before ignition."},
            {"stage": "Transition", "title": "C–H & O=O cleavage", "description": "Thermal energy initiates cleavage of C–H and O=O bonds (educational simplified view)."},
            {"stage": "Formation", "title": "C=O & O–H bond formation", "description": "Carbon forms double bonds to oxygen (CO₂) and hydrogen bonds to oxygen (H₂O)."},
            {"stage": "Products", "title": "CO₂ & 2 H₂O released", "description": "Balanced combustion products are formed with heat release."},
        ],
        "scientific_references": [
            "NIST Chemistry WebBook — Methane Combustion Thermochemistry",
            "Brown, LeMay, Bursten — Chemistry: The Central Science (Combustion Stoichiometry)",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_easy_hydrogen_combustion",
        "key": "hydrogen combustion h2 o2 water formation h2o synthesis",
        "aliases": ["hydrogen", "h2", "water_formation", "hydrogen_combustion"],
        "reaction_name": "Hydrogen Combustion",
        "difficulty": "easy",
        "equation": "2H2 + O2 -> 2H2O",
        "reaction_type": "Synthesis / Combustion",
        "reaction_category": "Combustion",
        "summary": (
            "Hydrogen gas reacts with oxygen gas to form water, releasing substantial thermal energy."
        ),
        "mechanism": (
            "Simplified educational summary: H–H single bonds and the O=O double bond cleave after ignition, "
            "recombining to form four strong O–H single bonds across two water molecules."
        ),
        "reactants": ["Hydrogen", "Oxygen"],
        "products": ["Water"],
        "reagents": ["Oxygen gas (O₂)"],
        "catalysts": [],
        "catalyst": None,
        "solvents": ["Gas phase"],
        "conditions": ["Ignition spark or flame", "Oxygen-rich environment", "Exothermic"],
        "temperature": "Ignition (~500–570 °C)",
        "pressure": "1 atm",
        "coefficients": {"reactants": [2, 1], "products": [2]},
        "smiles": {"reactants": ["[H][H]", "O=O"], "products": ["O"]},
        "safety_notes": (
            "Hydrogen–oxygen mixtures are explosive across a wide range of concentrations. "
            "Use strict ignition and ventilation controls."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "H–H (×2)", "from_element": "H", "to_element": "H", "order": 1.0, "description": "Two H–H single bonds break."},
                {"bond": "O=O", "from_element": "O", "to_element": "O", "order": 2.0, "description": "One O=O double bond breaks."},
            ],
            "formed_bonds": [
                {"bond": "O–H (×4)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Four O–H single bonds form in two H₂O molecules."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "H", "role": "Oxidized from 0 to +1"},
                {"element": "O", "role": "Reduced from 0 to -2"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "H₂ and O₂ molecules", "description": "Two diatomic H₂ molecules and one O₂ molecule enter the reaction."},
            {"stage": "Transition", "title": "H–H & O=O bond dissociation", "description": "Ignition energy breaks H–H and O=O bonds into reactive radicals (educational view)."},
            {"stage": "Formation", "title": "O–H bond formation", "description": "Oxygen forms two single covalent bonds with hydrogen atoms."},
            {"stage": "Products", "title": "Two H₂O molecules", "description": "Water molecules form as the stable combustion product."},
        ],
        "scientific_references": [
            "IUPAC Compendium of Chemical Terminology — Combustion",
            "Atkins & de Paula — Physical Chemistry (H₂–O₂ Reaction)",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_easy_acid_base_neutralization",
        "key": "acid base neutralization hcl naoh nacl sodium chloride salt water",
        "aliases": ["hcl_naoh", "acid_base", "neutralization", "hcl", "naoh"],
        "reaction_name": "Acid–Base Neutralization",
        "difficulty": "easy",
        "equation": "HCl + NaOH -> NaCl + H2O",
        "reaction_type": "Neutralization",
        "reaction_category": "Neutralization",
        "summary": (
            "Hydrochloric acid (strong acid) neutralizes sodium hydroxide (strong base) in aqueous "
            "solution to yield sodium chloride (ionic salt) and water."
        ),
        "mechanism": (
            "In water, H⁺ (from HCl) rapidly combines with OH⁻ (from NaOH) to form covalent H₂O, "
            "while Na⁺ and Cl⁻ remain as solvated spectator ions forming NaCl."
        ),
        "reactants": ["Hydrochloric Acid", "Sodium Hydroxide"],
        "products": ["Sodium Chloride", "Water"],
        "reagents": ["Aqueous HCl", "Aqueous NaOH"],
        "catalysts": [],
        "catalyst": None,
        "solvents": ["Water (aqueous)"],
        "conditions": ["Aqueous solution", "Room temperature", "Exothermic"],
        "temperature": "25 °C (room temperature)",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1, 1], "products": [1, 1]},
        "smiles": {"reactants": ["Cl", "[Na+].[OH-]"], "products": ["[Na+].[Cl-]", "O"]},
        "safety_notes": (
            "Concentrated HCl and NaOH are corrosive. Wear chemical-resistant gloves and eye protection."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "H–Cl", "from_element": "H", "to_element": "Cl", "order": 1.0, "description": "HCl dissociates into H⁺ and Cl⁻ in water."},
            ],
            "formed_bonds": [
                {"bond": "O–H", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Proton transfer to OH⁻ forms a new O–H bond in H₂O."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "H", "role": "Acidic proton transferred to hydroxide"},
                {"element": "O", "role": "Hydroxide oxygen accepting proton"},
                {"element": "Cl", "role": "Spectator anion (Cl⁻)"},
                {"element": "Na", "role": "Spectator cation (Na⁺)"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Acid & base ions", "description": "HCl and NaOH (Na⁺ + OH⁻) are present in aqueous medium."},
            {"stage": "Transition", "title": "Proton transfer", "description": "The proton (H⁺) is transferred from HCl toward the hydroxide oxygen (OH⁻)."},
            {"stage": "Formation", "title": "Water & ionic pair", "description": "A covalent O–H bond forms to produce H₂O while Na⁺ and Cl⁻ pair electrostatically."},
            {"stage": "Products", "title": "NaCl & H₂O", "description": "Neutral aqueous sodium chloride and water are produced."},
        ],
        "scientific_references": [
            "IUPAC Gold Book — Neutralization",
            "Zumdahl — Chemical Principles (Strong Acid–Strong Base Neutralization)",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_easy_ethene_hydrogenation",
        "key": "ethene hydrogenation ethylene ethane addition hydrogen c2h4 c2h6",
        "aliases": ["ethene_hydrogenation", "ethylene_hydrogenation", "hydrogenation_ethene"],
        "reaction_name": "Ethene Hydrogenation",
        "difficulty": "easy",
        "equation": "C2H4 + H2 -> C2H6",
        "reaction_type": "Addition / Hydrogenation",
        "reaction_category": "Hydrogenation",
        "summary": (
            "Molecular hydrogen adds across the C=C double bond of ethene on a metal catalyst "
            "to produce ethane, converting sp² carbons to sp³ carbons."
        ),
        "mechanism": (
            "Catalytic syn-addition: H₂ dissociates on a Ni, Pd, or Pt surface; ethene adsorbs via "
            "its π bond, and two hydrogen atoms add sequentially to the two carbons."
        ),
        "reactants": ["Ethene", "Hydrogen"],
        "products": ["Ethane"],
        "reagents": ["Hydrogen gas (H₂)"],
        "catalysts": ["Nickel (Ni)", "Palladium (Pd/C)", "Platinum (Pt)"],
        "catalyst": "Nickel, palladium, or platinum",
        "solvents": ["Gas phase or inert solvent (ethanol/ethyl acetate)"],
        "conditions": ["Metal catalyst (Ni/Pd/Pt)", "1–3 atm H₂", "Mild temperature"],
        "temperature": "25–150 °C (catalyst dependent)",
        "pressure": "1–5 atm H₂",
        "coefficients": {"reactants": [1, 1], "products": [1]},
        "smiles": {"reactants": ["C=C", "[H][H]"], "products": ["CC"]},
        "safety_notes": (
            "Hydrogen is highly flammable and pyrophoric catalysts (Pd/C, Raney Ni) can ignite in air."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "H–H", "from_element": "H", "to_element": "H", "order": 1.0, "description": "The H–H bond dissociates on the metal catalyst."},
            ],
            "formed_bonds": [
                {"bond": "C–H (×2)", "from_element": "C", "to_element": "H", "order": 1.0, "description": "Two new C–H σ bonds form across the former alkene carbons."},
            ],
            "changed_bond_orders": [
                {"bond": "C–C", "from_element": "C", "to_element": "C", "old_order": 2.0, "new_order": 1.0, "description": "The C=C double bond reduces to a C–C single bond."},
            ],
            "participating_atoms": [
                {"element": "C", "role": "Alkene carbons rehybridizing from sp² to sp³"},
                {"element": "H", "role": "Added across the C=C π bond"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Ethene & H₂ approach catalyst", "description": "Planar C₂H₄ and H₂ approach the heterogeneous metal surface."},
            {"stage": "Transition", "title": "π-Bond & H–H activation", "description": "The C=C π bond and H–H σ bond weaken on the catalyst surface."},
            {"stage": "Formation", "title": "Syn addition of C–H", "description": "Two hydrogen atoms attach to the same face of the C–C bond."},
            {"stage": "Products", "title": "Tetrahedral ethane released", "description": "Saturated C₂H₆ desorbs with C–C single bond geometry."},
        ],
        "scientific_references": [
            "Clayden, Greeves & Warren — Organic Chemistry (Catalytic Hydrogenation)",
            "Carey & Sundberg — Advanced Organic Chemistry, Part B",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_med_fischer_esterification",
        "key": "esterification acetic acid ethanol ethyl acetate fischer ch3cooh c2h5oh",
        "aliases": ["esterification", "ethyl_acetate", "fischer", "acetic_acid_ethanol", "fischer_esterification"],
        "reaction_name": "Fischer Esterification",
        "difficulty": "medium",
        "equation": "CH3COOH + C2H5OH -> CH3COOC2H5 + H2O",
        "reaction_type": "Esterification",
        "reaction_category": "Esterification",
        "summary": (
            "Acetic acid reacts with ethanol in the presence of an acid catalyst under reflux "
            "to form ethyl acetate and water in a reversible equilibrium."
        ),
        "mechanism": (
            "Acid-catalyzed nucleophilic acyl substitution: protonation of the carbonyl oxygen activates "
            "acetic acid; ethanol attacks the carbonyl carbon to form a tetrahedral intermediate, which "
            "undergoes proton transfer and eliminates water to give ethyl acetate."
        ),
        "reactants": ["Acetic Acid", "Ethanol"],
        "products": ["Ethyl Acetate", "Water"],
        "reagents": ["Ethanol", "Acetic acid"],
        "catalysts": ["Concentrated H₂SO₄ (trace)"],
        "catalyst": "Concentrated sulfuric acid (H₂SO₄)",
        "solvents": ["Ethanol (reactant/solvent)"],
        "conditions": ["Acid catalyst (H₂SO₄)", "Reflux heating", "Reversible equilibrium"],
        "temperature": "~78 °C (reflux)",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1, 1], "products": [1, 1]},
        "smiles": {"reactants": ["CC(=O)O", "CCO"], "products": ["CC(=O)OCC", "O"]},
        "safety_notes": (
            "Ethanol and ethyl acetate are volatile and flammable; concentrated sulfuric acid is strongly corrosive."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "C–OH (acyl)", "from_element": "C", "to_element": "O", "order": 1.0, "description": "The hydroxyl group leaves from the acyl carbon as water."},
                {"bond": "O–H (alcohol)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Ethanol loses its O–H proton during condensation."},
            ],
            "formed_bonds": [
                {"bond": "C–O (ester)", "from_element": "C", "to_element": "O", "order": 1.0, "description": "A new ester C–O bond connects the acyl carbon and ethoxy oxygen."},
                {"bond": "O–H (water)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Water is eliminated as a condensation by-product."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "C", "role": "Electrophilic carbonyl carbon"},
                {"element": "O", "role": "Alcohol oxygen acting as nucleophile; acyl OH leaving as H₂O"},
                {"element": "H", "role": "Transferred during acid-catalyzed dehydration"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Carbonyl protonation", "description": "Trace H₂SO₄ protonates the carbonyl oxygen of acetic acid, increasing electrophilicity."},
            {"stage": "Transition", "title": "Tetrahedral intermediate", "description": "Ethanol attacks the carbonyl carbon to form a tetrahedral intermediate."},
            {"stage": "Formation", "title": "Loss of H₂O & C=O recovery", "description": "Proton transfer converts –OH into –OH₂⁺, which leaves as H₂O while C=O reforms."},
            {"stage": "Products", "title": "Ethyl acetate & water", "description": "Deprotonation yields neutral ethyl acetate and water."},
        ],
        "scientific_references": [
            "Clayden, Greeves & Warren — Organic Chemistry (Nucleophilic Acyl Substitution)",
            "Vogel's Textbook of Practical Organic Chemistry (Fischer Esterification)",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_med_sn2_substitution",
        "key": "sn2 nucleophilic substitution bromoethane hydroxide ethanol bromide c2h5br oh",
        "aliases": ["sn2", "sn2_substitution", "nucleophilic_substitution", "bromoethane_oh"],
        "reaction_name": "SN2 Nucleophilic Substitution",
        "difficulty": "medium",
        "equation": "C2H5Br + OH- -> C2H5OH + Br-",
        "reaction_type": "Nucleophilic Substitution (SN2)",
        "reaction_category": "Substitution",
        "summary": (
            "Hydroxide ion attacks bromoethane in a concerted bimolecular (SN2) mechanism, "
            "displacing bromide ion to form ethanol with inversion of configuration."
        ),
        "mechanism": (
            "Concerted backside attack: the OH⁻ nucleophile approaches the α-carbon 180° opposite "
            "the C–Br bond, passing through a pentacoordinate transition state as C–O forms and C–Br breaks."
        ),
        "reactants": ["Bromoethane", "Hydroxide Ion"],
        "products": ["Ethanol", "Bromide Ion"],
        "reagents": ["Aqueous NaOH or KOH (OH⁻ source)"],
        "catalysts": [],
        "catalyst": None,
        "solvents": ["Aqueous ethanol / polar aprotic or protic medium"],
        "conditions": ["Strong nucleophile (OH⁻)", "Warming (50–60 °C)", "Concerted bimolecular step"],
        "temperature": "50–60 °C",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1, 1], "products": [1, 1]},
        "smiles": {"reactants": ["CCBr", "[OH-]"], "products": ["CCO", "[Br-]"]},
        "safety_notes": (
            "Bromoethane is volatile, flammable, and a suspected carcinogen; hydroxide solutions are caustic."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "C–Br", "from_element": "C", "to_element": "Br", "order": 1.0, "description": "The polar C–Br bond cleaves heterolytically as Br⁻ departs."},
            ],
            "formed_bonds": [
                {"bond": "C–O", "from_element": "C", "to_element": "O", "order": 1.0, "description": "A new C–O σ bond forms via backside nucleophilic attack by OH⁻."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "C", "role": "Electrophilic α-carbon undergoing umbrella inversion"},
                {"element": "O", "role": "Attacking hydroxide nucleophile"},
                {"element": "Br", "role": "Leaving group departing as Br⁻"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Backside approach", "description": "Hydroxide ion approaches the α-carbon of bromoethane 180° opposite the C–Br bond."},
            {"stage": "Transition", "title": "Pentacoordinate transition state", "description": "C–O bond formation and C–Br bond cleavage occur simultaneously in one concerted step."},
            {"stage": "Formation", "title": "Bromide departure", "description": "The C–Br bond breaks completely, releasing Br⁻ as the leaving group."},
            {"stage": "Products", "title": "Ethanol & bromide", "description": "Ethanol forms with inverted geometry alongside bromide ion."},
        ],
        "scientific_references": [
            "McMurry — Organic Chemistry (SN2 Mechanism & Stereochemistry)",
            "IUPAC Gold Book — Bimolecular Nucleophilic Substitution",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_med_ethanol_oxidation_ethanal",
        "key": "ethanol oxidation ethanal acetaldehyde pcc alcohol aldehyde c2h5oh ch3cho",
        "aliases": ["ethanol_to_ethanal", "ethanal_oxidation", "pcc_oxidation", "alcohol_to_aldehyde"],
        "reaction_name": "Ethanol Oxidation to Ethanal",
        "difficulty": "medium",
        "equation": "2C2H5OH + O2 -> 2CH3CHO + 2H2O",
        "reaction_type": "Controlled Oxidation",
        "reaction_category": "Oxidation",
        "summary": (
            "Ethanol undergoes controlled partial oxidation to ethanal (acetaldehyde) and water, "
            "converting a primary alcohol C–O single bond into an aldehyde C=O double bond."
        ),
        "mechanism": (
            "Simplified educational oxidation: Removal of two hydrogen equivalents (one α-C–H and one O–H) "
            "converts the primary alcohol into ethanal. In synthesis, mild anhydrous oxidants (e.g., PCC) "
            "or catalytic dehydrogenation/controlled O₂ oxidation prevent over-oxidation to acetic acid."
        ),
        "reactants": ["Ethanol", "Oxygen"],
        "products": ["Ethanal", "Water"],
        "reagents": ["Controlled oxidant (O₂ / Ag or Cu catalyst, or PCC in lab synthesis)"],
        "catalysts": ["Cu / Ag catalyst (industrial) or PCC stoichiometric oxidant"],
        "catalyst": "Copper/Silver catalyst (or PCC)",
        "solvents": ["Gas phase or anhydrous CH₂Cl₂ (for PCC)"],
        "conditions": ["Controlled mild oxidation", "Distillation of volatile ethanal"],
        "temperature": "250–300 °C (catalytic) or 25 °C (PCC)",
        "pressure": "1 atm",
        "coefficients": {"reactants": [2, 1], "products": [2, 2]},
        "smiles": {"reactants": ["CCO", "O=O"], "products": ["CC=O", "O"]},
        "safety_notes": (
            "Ethanal is volatile and flammable; chromium-based laboratory oxidants (PCC) are toxic and hazardous."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "C–H (α, ×2)", "from_element": "C", "to_element": "H", "order": 1.0, "description": "One α-C–H bond is cleaved per ethanol molecule."},
                {"bond": "O–H (×2)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "The hydroxyl O–H bond cleaves during oxidation."},
                {"bond": "O=O", "from_element": "O", "to_element": "O", "order": 2.0, "description": "Molecular oxygen accepts the removed hydrogen equivalents."},
            ],
            "formed_bonds": [
                {"bond": "O–H (water, ×4)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Two water molecules form as by-products."},
            ],
            "changed_bond_orders": [
                {"bond": "C–O", "from_element": "C", "to_element": "O", "old_order": 1.0, "new_order": 2.0, "description": "The alcohol C–O single bond increases to an aldehyde C=O double bond."},
            ],
            "participating_atoms": [
                {"element": "C", "role": "α-Carbon oxidized from -1 to +1"},
                {"element": "O", "role": "Alcohol oxygen forming carbonyl C=O; O₂ reduced to H₂O"},
                {"element": "H", "role": "Removed from α-C and O to form H₂O"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Primary alcohol & oxidant", "description": "Ethanol interacts with the controlled oxidizing system."},
            {"stage": "Transition", "title": "O–H and α-C–H cleavage", "description": "Proton and hydride/hydrogen equivalents are abstracted from the –CH₂OH group."},
            {"stage": "Formation", "title": "Carbonyl C=O formation", "description": "The C–O bond order increases from 1 to 2, producing ethanal."},
            {"stage": "Products", "title": "Ethanal & water", "description": "Volatile ethanal is isolated before further oxidation to acetic acid."},
        ],
        "scientific_references": [
            "Clayden, Greeves & Warren — Organic Chemistry (Oxidation of Alcohols)",
            "Carey & Sundberg — Selective Oxidation to Aldehydes",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_med_ethanol_full_oxidation",
        "key": "ethanol oxidation acetic acid alcohol oxygen ch3cooh",
        "aliases": ["ethanol_oxidation", "alcohol_oxidation"],
        "reaction_name": "Ethanol Oxidation to Acetic Acid",
        "difficulty": "medium",
        "equation": "C2H5OH + O2 -> CH3COOH + H2O",
        "reaction_type": "Oxidation",
        "reaction_category": "Oxidation",
        "summary": (
            "Ethanol is fully oxidized to acetic acid and water by oxygen or strong aqueous oxidants, "
            "passing sequentially through an ethanal intermediate."
        ),
        "mechanism": (
            "Two-stage oxidation: ethanol is first oxidized to ethanal (acetaldehyde), then hydrated "
            "and oxidized further to acetic acid."
        ),
        "reactants": ["Ethanol", "Oxygen"],
        "products": ["Acetic Acid", "Water"],
        "reagents": ["Oxygen or strong aqueous oxidant (K₂Cr₂O₇ / KMnO₄)"],
        "catalysts": [],
        "catalyst": None,
        "solvents": ["Aqueous acidic medium"],
        "conditions": ["Strong oxidizing conditions", "Acidic medium", "Heating"],
        "temperature": "Reflux / depends on oxidant",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1, 1], "products": [1, 1]},
        "smiles": {"reactants": ["CCO", "O=O"], "products": ["CC(=O)O", "O"]},
        "safety_notes": (
            "Strong oxidizers are corrosive and react vigorously with organic alcohols."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "C–H (×2)", "from_element": "C", "to_element": "H", "order": 1.0, "description": "Two α-C–H bonds are removed from the –CH₂OH carbon."},
                {"bond": "O=O", "from_element": "O", "to_element": "O", "order": 2.0, "description": "Oxygen cleaves to supply carbonyl oxygen and form water."},
            ],
            "formed_bonds": [
                {"bond": "C=O", "from_element": "C", "to_element": "O", "order": 2.0, "description": "Carboxylic C=O double bond forms."},
                {"bond": "O–H (water)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Water forms as by-product."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "C", "role": "α-Carbon oxidized from -1 to +3"},
                {"element": "O", "role": "Incorporated into carboxyl group and H₂O"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Ethanol & oxidant", "description": "Ethanol and oxygen/oxidizing medium are combined."},
            {"stage": "Transition", "title": "Aldehyde intermediate", "description": "Initial α-C–H and O–H removal forms ethanal (CH₃CHO)."},
            {"stage": "Formation", "title": "Carboxylic acid oxidation", "description": "Hydration and second oxidation convert ethanal into acetic acid."},
            {"stage": "Products", "title": "Acetic acid & water", "description": "CH₃COOH and H₂O remain as final products."},
        ],
        "scientific_references": [
            "McMurry — Organic Chemistry (Oxidation of Primary Alcohols)",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_hard_diels_alder",
        "key": "diels alder cycloaddition cyclopentadiene maleic anhydride norbornene pericyclic",
        "aliases": ["diels_alder", "diels-alder", "cycloaddition", "cyclopentadiene_maleic_anhydride"],
        "reaction_name": "Diels–Alder Cycloaddition",
        "difficulty": "hard",
        "equation": "C5H6 + C4H2O3 -> C9H8O3",
        "reaction_type": "[4+2] Cycloaddition",
        "reaction_category": "Cycloaddition",
        "summary": (
            "Cyclopentadiene (4π conjugated diene) undergoes a concerted [4+2] pericyclic cycloaddition "
            "with maleic anhydride (2π dienophile) to yield the bicyclic endo-norbornene anhydride adduct."
        ),
        "mechanism": (
            "Concerted [4+2] pericyclic reaction: six π electrons reorganize simultaneously in a cyclic "
            "aromatic transition state, forming two new C–C σ bonds and one shifted C=C π bond while "
            "preferring the endo stereoisomer due to secondary orbital overlap."
        ),
        "reactants": ["Cyclopentadiene", "Maleic Anhydride"],
        "products": ["endo-Norbornene-5,6-dicarboxylic Anhydride"],
        "reagents": ["Cyclopentadiene (freshly cracked)", "Maleic anhydride"],
        "catalysts": [],
        "catalyst": None,
        "solvents": ["Ethyl acetate or diethyl ether"],
        "conditions": ["Concerted pericyclic [4+2]", "Endo-selective", "0–25 °C"],
        "temperature": "0–25 °C (exothermic)",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1, 1], "products": [1]},
        "smiles": {
            "reactants": ["C1=CC=CC1", "O=C1OC(=O)C=C1"],
            "products": ["O=C1OC(=O)[C@@H]2[C@H]1[C@@H]1C=C[C@H]2C1"],
        },
        "safety_notes": (
            "Maleic anhydride is corrosive and a respiratory sensitizer; cyclopentadiene is volatile and flammable."
        ),
        "bond_changes": {
            "broken_bonds": [],
            "formed_bonds": [
                {"bond": "C–C σ (×2)", "from_element": "C", "to_element": "C", "order": 1.0, "description": "Two new C–C σ bonds close the bicyclic 6-membered ring."},
            ],
            "changed_bond_orders": [
                {"bond": "C=C → C–C (×3 π bonds)", "from_element": "C", "to_element": "C", "old_order": 2.0, "new_order": 1.0, "description": "Three C=C π bonds convert into two new C–C σ bonds and one shifted C=C double bond."},
            ],
            "participating_atoms": [
                {"element": "C", "role": "C1–C4 of diene and C=C of dienophile forming the 6-membered ring"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "s-cis Diene & dienophile", "description": "Cyclopentadiene (locked s-cis) approaches electron-poor maleic anhydride."},
            {"stage": "Transition", "title": "6π Pericyclic transition state", "description": "Six π electrons flow cyclically in a concerted, stereospecific endo alignment."},
            {"stage": "Formation", "title": "Two C–C σ bonds & shifted π bond", "description": "Two C–C σ bonds form simultaneously as a new C=C double bond forms at C5–C6."},
            {"stage": "Products", "title": "Bicyclic endo adduct", "description": "Rigid bicyclic norbornene anhydride product is formed."},
        ],
        "scientific_references": [
            "Woodward & Hoffmann — Conservation of Orbital Symmetry",
            "Clayden, Greeves & Warren — Organic Chemistry (Pericyclic Reactions)",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_hard_aldol_condensation",
        "key": "aldol condensation acetaldehyde ethanal crotonaldehyde c4h6o enolate dehydration",
        "aliases": ["aldol", "aldol_condensation", "acetaldehyde_aldol", "crotonaldehyde"],
        "reaction_name": "Aldol Condensation (Acetaldehyde)",
        "difficulty": "hard",
        "equation": "2CH3CHO -> CH3CH=CHCHO + H2O",
        "reaction_type": "Condensation",
        "reaction_category": "Condensation",
        "summary": (
            "Two equivalents of acetaldehyde (ethanal) couple under base catalysis to form a β-hydroxy "
            "aldehyde (aldol intermediate), which dehydrates upon warming to crotonaldehyde (but-2-enal) and water."
        ),
        "mechanism": (
            "Base-catalyzed α-deprotonation gives a resonance-stabilized enolate nucleophile that attacks "
            "a second acetaldehyde carbonyl carbon (forming the C–C bond of 3-hydroxybutanal); heating then "
            "drives E1cb dehydration to the conjugated α,β-unsaturated aldehyde."
        ),
        "reactants": ["Ethanal (Acetaldehyde)"],
        "products": ["Crotonaldehyde (But-2-enal)", "Water"],
        "reagents": ["Dilute aqueous NaOH (base catalyst)"],
        "catalysts": ["OH⁻ (NaOH catalyst)"],
        "catalyst": "Aqueous NaOH (catalytic base)",
        "solvents": ["Water / ethanol"],
        "conditions": ["Base catalyst (NaOH)", "Aldol addition then heat dehydration", "Conjugated enal"],
        "temperature": "10–25 °C (addition), then 60–80 °C (dehydration)",
        "pressure": "1 atm",
        "coefficients": {"reactants": [2], "products": [1, 1]},
        "smiles": {"reactants": ["CC=O"], "products": ["C/C=C/C=O", "O"]},
        "safety_notes": (
            "Acetaldehyde is extremely volatile and flammable (bp 20 °C); crotonaldehyde is toxic and lachrymatory."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "C–H (α, ×2)", "from_element": "C", "to_element": "H", "order": 1.0, "description": "Two α-C–H bonds are lost during enolate formation and E1cb dehydration."},
            ],
            "formed_bonds": [
                {"bond": "C=C (conjugated)", "from_element": "C", "to_element": "C", "order": 2.0, "description": "A new C–C σ bond forms during aldol addition and converts to a C=C double bond after H₂O loss."},
                {"bond": "O–H (water)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Water is eliminated from the β-hydroxy aldehyde intermediate."},
            ],
            "changed_bond_orders": [
                {"bond": "C=O → C–O (in one carbonyl)", "from_element": "C", "to_element": "O", "old_order": 2.0, "new_order": 1.0, "description": "One carbonyl oxygen accepts H and leaves as H₂O during dehydration."},
            ],
            "participating_atoms": [
                {"element": "C", "role": "α-Carbon nucleophile attacking electrophilic carbonyl carbon"},
                {"element": "O", "role": "Former carbonyl oxygen eliminated as H₂O"},
                {"element": "H", "role": "α-Protons transferred in enolization and dehydration"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Enolate generation", "description": "Catalytic OH⁻ removes an α-proton from one ethanal molecule to form an enolate."},
            {"stage": "Transition", "title": "Nucleophilic C–C addition", "description": "The enolate α-carbon attacks the carbonyl carbon of a second ethanal molecule (forming 3-hydroxybutanal intermediate)."},
            {"stage": "Formation", "title": "E1cb dehydration", "description": "Upon warming, loss of a second α-proton and OH⁻ eliminates H₂O to generate a C=C bond."},
            {"stage": "Products", "title": "Crotonaldehyde & H₂O", "description": "Conjugated (E)-but-2-enal and water are produced."},
        ],
        "scientific_references": [
            "Clayden, Greeves & Warren — Organic Chemistry (Enolates & Aldol Condensation)",
            "Carey & Sundberg — Reactions of Enols and Enolates",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_hard_benzene_nitration",
        "key": "electrophilic aromatic substitution benzene nitration hno3 h2so4 nitrobenzene",
        "aliases": ["benzene_nitration", "nitration", "nitration_of_benzene", "eas_nitration"],
        "reaction_name": "Electrophilic Aromatic Substitution (Benzene Nitration)",
        "difficulty": "hard",
        "equation": "C6H6 + HNO3 -> C6H5NO2 + H2O",
        "reaction_type": "Electrophilic Aromatic Substitution",
        "reaction_category": "Electrophilic Aromatic Substitution",
        "summary": (
            "Benzene reacts with concentrated nitric acid in the presence of concentrated sulfuric acid "
            "to yield nitrobenzene and water via a nitronium ion (NO₂⁺) electrophile."
        ),
        "mechanism": (
            "Sulfuric acid protonates HNO₃ to generate the strong nitronium electrophile (NO₂⁺). "
            "The benzene π system attacks NO₂⁺ to form a resonance-stabilized arenium (Wheland) σ-complex; "
            "deprotonation restores aromaticity to give nitrobenzene."
        ),
        "reactants": ["Benzene", "Nitric Acid"],
        "products": ["Nitrobenzene", "Water"],
        "reagents": ["Concentrated HNO₃"],
        "catalysts": ["Concentrated H₂SO₄"],
        "catalyst": "Concentrated sulfuric acid (H₂SO₄)",
        "solvents": ["Mixed acid (HNO₃ / H₂SO₄)"],
        "conditions": ["Concentrated H₂SO₄ catalyst", "Temperature controlled 50–55 °C", "Electrophilic nitronium NO₂⁺"],
        "temperature": "50–55 °C (controlled to avoid dinitration)",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1, 1], "products": [1, 1]},
        "smiles": {"reactants": ["c1ccccc1", "O=[N+]([O-])O"], "products": ["O=[N+]([O-])c1ccccc1", "O"]},
        "safety_notes": (
            "Benzene is carcinogenic and flammable; mixed nitrating acids are strongly oxidizing and corrosive; "
            "nitrobenzene is toxic."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "C–H (aryl)", "from_element": "C", "to_element": "H", "order": 1.0, "description": "One aromatic C–H bond breaks during rearomatization."},
                {"bond": "N–OH", "from_element": "N", "to_element": "O", "order": 1.0, "description": "HNO₃ loses –OH (protonated to H₂O) to generate NO₂⁺."},
            ],
            "formed_bonds": [
                {"bond": "C–N (aryl)", "from_element": "C", "to_element": "N", "order": 1.0, "description": "A new C–N bond links the benzene ring to the nitro group."},
                {"bond": "O–H (water)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Water forms from the displaced proton and nitric acid –OH."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "C", "role": "Aromatic ring carbon undergoing electrophilic substitution"},
                {"element": "N", "role": "Electrophilic nitronium nitrogen"},
                {"element": "H", "role": "Removed from arenium intermediate to restore aromaticity"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Nitronium ion generation", "description": "H₂SO₄ protonates HNO₃, releasing H₂O and generating linear NO₂⁺."},
            {"stage": "Transition", "title": "Arenium (σ-complex) formation", "description": "Benzene π electrons attack NO₂⁺, temporarily breaking aromaticity."},
            {"stage": "Formation", "title": "Deprotonation restores aromaticity", "description": "HSO₄⁻ removes the sp³ C–H proton, restoring the aromatic sextet."},
            {"stage": "Products", "title": "Nitrobenzene & water", "description": "Nitrobenzene and water are formed."},
        ],
        "scientific_references": [
            "Morrison & Boyd — Organic Chemistry (Electrophilic Aromatic Substitution)",
            "Clayden, Greeves & Warren — Nitration of Benzene",
        ],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_easy_water_electrolysis",
        "key": "decomposition water electrolysis hydrogen oxygen 2h2o",
        "aliases": ["electrolysis", "water_decomposition", "water_electrolysis"],
        "reaction_name": "Water Electrolysis",
        "difficulty": "easy",
        "equation": "2H2O -> 2H2 + O2",
        "reaction_type": "Decomposition",
        "reaction_category": "Decomposition",
        "summary": (
            "Water splits into hydrogen and oxygen gases when a direct electric current passes through it."
        ),
        "mechanism": (
            "At the cathode, water is reduced to H₂ gas; at the anode, water is oxidized to O₂ gas."
        ),
        "reactants": ["Water"],
        "products": ["Hydrogen", "Oxygen"],
        "reagents": ["Supporting electrolyte (e.g., dilute H₂SO₄ or Na₂SO₄)"],
        "catalysts": ["Platinum or inert electrodes"],
        "catalyst": "Electrode surface (Pt / Ni)",
        "solvents": ["Aqueous electrolyte"],
        "conditions": ["Direct electric current (>1.23 V)", "Aqueous solution"],
        "temperature": "Room temperature",
        "pressure": "1 atm",
        "coefficients": {"reactants": [2], "products": [2, 1]},
        "smiles": {"reactants": ["O"], "products": ["[H][H]", "O=O"]},
        "safety_notes": (
            "Collect H₂ and O₂ separately; mixed gases are explosive on ignition."
        ),
        "bond_changes": {
            "broken_bonds": [
                {"bond": "O–H (×4)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Four O–H bonds cleave across two H₂O molecules."},
            ],
            "formed_bonds": [
                {"bond": "H–H (×2)", "from_element": "H", "to_element": "H", "order": 1.0, "description": "Two H₂ molecules form at the cathode."},
                {"bond": "O=O", "from_element": "O", "to_element": "O", "order": 2.0, "description": "One O₂ molecule forms at the anode."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "H", "role": "Reduced from +1 to 0 at cathode"},
                {"element": "O", "role": "Oxidized from -2 to 0 at anode"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Aqueous H₂O molecules", "description": "Water molecules surround the cathode and anode."},
            {"stage": "Transition", "title": "Electrochemical O–H cleavage", "description": "Applied potential drives reduction at the cathode and oxidation at the anode."},
            {"stage": "Formation", "title": "H₂ & O₂ gas evolution", "description": "H–H and O=O bonds form at separate electrodes."},
            {"stage": "Products", "title": "2 H₂ + O₂ gases", "description": "Hydrogen and oxygen evolve in a 2:1 molar ratio."},
        ],
        "scientific_references": ["Atkins & de Paula — Physical Chemistry (Electrolysis of Water)"],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_med_haber_bosch",
        "key": "haber bosch ammonia nitrogen hydrogen synthesis n2 3h2 2nh3",
        "aliases": ["haber", "haber_bosch", "ammonia_synthesis"],
        "reaction_name": "Haber–Bosch Ammonia Synthesis",
        "difficulty": "medium",
        "equation": "N2 + 3H2 -> 2NH3",
        "reaction_type": "Synthesis",
        "reaction_category": "Synthesis",
        "summary": "Nitrogen and hydrogen combine catalytically at high temperature and pressure to form ammonia.",
        "mechanism": "Dissociative chemisorption of N₂ and H₂ on an iron catalyst surface followed by stepwise N–H bond formation.",
        "reactants": ["Nitrogen", "Hydrogen"],
        "products": ["Ammonia"],
        "reagents": ["Nitrogen gas (N₂)", "Hydrogen gas (H₂)"],
        "catalysts": ["Promoted iron (Fe/K₂O/Al₂O₃)"],
        "catalyst": "Iron-based catalyst",
        "solvents": ["Gas phase"],
        "conditions": ["Iron catalyst", "High pressure (150–250 atm)", "400–500 °C"],
        "temperature": "400–500 °C",
        "pressure": "150–250 atm",
        "coefficients": {"reactants": [1, 3], "products": [2]},
        "smiles": {"reactants": ["N#N", "[H][H]"], "products": ["N"]},
        "safety_notes": "Ammonia is toxic and corrosive; high-pressure hydrogen requires specialist industrial containment.",
        "bond_changes": {
            "broken_bonds": [
                {"bond": "N≡N", "from_element": "N", "to_element": "N", "order": 3.0, "description": "Strong N≡N triple bond dissociates on the iron surface."},
                {"bond": "H–H (×3)", "from_element": "H", "to_element": "H", "order": 1.0, "description": "Three H–H single bonds dissociate."},
            ],
            "formed_bonds": [
                {"bond": "N–H (×6)", "from_element": "N", "to_element": "H", "order": 1.0, "description": "Six N–H bonds form across two NH₃ molecules."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "N", "role": "Reduced from 0 to -3"},
                {"element": "H", "role": "Oxidized from 0 to +1"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "N₂ & H₂ adsorption", "description": "Nitrogen and hydrogen adsorb onto active iron sites."},
            {"stage": "Transition", "title": "N≡N cleavage", "description": "Dissociation of the strong N≡N triple bond is the rate-limiting step."},
            {"stage": "Formation", "title": "Stepwise hydrogenation", "description": "Surface N atoms combine sequentially with H atoms (NH, NH₂, NH₃)."},
            {"stage": "Products", "title": "Ammonia desorption", "description": "Two NH₃ molecules desorb from the catalyst."},
        ],
        "scientific_references": ["Ertl — Reactions at Surfaces: Haber–Bosch Mechanism (Nobel Lecture)"],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_easy_h2o2_decomposition",
        "key": "hydrogen peroxide decomposition water oxygen 2h2o2",
        "aliases": ["hydrogen_peroxide", "peroxide_decomposition", "h2o2"],
        "reaction_name": "Hydrogen Peroxide Decomposition",
        "difficulty": "easy",
        "equation": "2H2O2 -> 2H2O + O2",
        "reaction_type": "Decomposition",
        "reaction_category": "Decomposition",
        "summary": "Hydrogen peroxide disproportionates into water and oxygen gas, accelerated by MnO₂ or catalase.",
        "mechanism": "Weak O–O peroxide bonds cleave, yielding H₂O and molecular O₂.",
        "reactants": ["Hydrogen Peroxide"],
        "products": ["Water", "Oxygen"],
        "reagents": ["Aqueous H₂O₂"],
        "catalysts": ["Manganese dioxide (MnO₂)"],
        "catalyst": "Manganese dioxide (MnO₂, optional)",
        "solvents": ["Water (aqueous)"],
        "conditions": ["Catalyst (MnO₂) accelerates rate", "Exothermic", "O₂ gas evolution"],
        "temperature": "Room temperature",
        "pressure": "1 atm",
        "coefficients": {"reactants": [2], "products": [2, 1]},
        "smiles": {"reactants": ["[H]OO[H]"], "products": ["O", "O=O"]},
        "safety_notes": "Concentrated hydrogen peroxide is corrosive and a strong oxidizer.",
        "bond_changes": {
            "broken_bonds": [
                {"bond": "O–O (×2)", "from_element": "O", "to_element": "O", "order": 1.0, "description": "Weak peroxide O–O bonds cleave."},
            ],
            "formed_bonds": [
                {"bond": "O=O", "from_element": "O", "to_element": "O", "order": 2.0, "description": "Molecular O=O forms."},
            ],
            "changed_bond_orders": [],
            "participating_atoms": [
                {"element": "O", "role": "Disproportionates from -1 to -2 (H₂O) and 0 (O₂)"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Hydrogen peroxide", "description": "Two H₂O₂ molecules interact with MnO₂ or iodide catalyst."},
            {"stage": "Transition", "title": "Peroxide O–O cleavage", "description": "Weak O–O single bonds cleave rapidly."},
            {"stage": "Formation", "title": "O=O recombination", "description": "Water forms and oxygen atoms combine to yield O₂."},
            {"stage": "Products", "title": "Water & O₂ gas", "description": "Two H₂O molecules and one O₂ molecule are produced."},
        ],
        "scientific_references": ["Greenwood & Earnshaw — Chemistry of the Elements (Hydrogen Peroxide)"],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_med_ethanol_dehydration",
        "key": "ethanol dehydration ethene ethylene elimination c2h5oh c2h4",
        "aliases": ["ethanol_dehydration", "ethene_from_ethanol"],
        "reaction_name": "Ethanol Dehydration",
        "difficulty": "medium",
        "equation": "C2H5OH -> C2H4 + H2O",
        "reaction_type": "Elimination",
        "reaction_category": "Elimination",
        "summary": "Ethanol undergoes acid-catalyzed β-elimination at ~170 °C to produce ethene and water.",
        "mechanism": "Protonation of –OH converts it to a good leaving group (–OH₂⁺); loss of H₂O and a β-proton yields ethene.",
        "reactants": ["Ethanol"],
        "products": ["Ethene", "Water"],
        "reagents": ["Ethanol"],
        "catalysts": ["Concentrated H₂SO₄ or Al₂O₃"],
        "catalyst": "Concentrated sulfuric acid or alumina",
        "solvents": ["Neat / acid medium"],
        "conditions": ["Concentrated acid catalyst", "High temperature (~170 °C)"],
        "temperature": "170 °C",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1], "products": [1, 1]},
        "smiles": {"reactants": ["CCO"], "products": ["C=C", "O"]},
        "safety_notes": "Hot concentrated H₂SO₄ is severely corrosive; ethene gas is flammable.",
        "bond_changes": {
            "broken_bonds": [
                {"bond": "C–O", "from_element": "C", "to_element": "O", "order": 1.0, "description": "Protonated hydroxyl departs as H₂O."},
                {"bond": "C–H (β)", "from_element": "C", "to_element": "H", "order": 1.0, "description": "β-Hydrogen is removed to form the alkene."},
            ],
            "formed_bonds": [
                {"bond": "O–H (water)", "from_element": "O", "to_element": "H", "order": 1.0, "description": "Water molecule forms."},
            ],
            "changed_bond_orders": [
                {"bond": "C–C → C=C", "from_element": "C", "to_element": "C", "old_order": 1.0, "new_order": 2.0, "description": "Single C–C bond becomes a C=C double bond."},
            ],
            "participating_atoms": [
                {"element": "C", "role": "Rehybridizes from sp³ to sp²"},
                {"element": "O", "role": "Leaves as H₂O"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Alcohol protonation", "description": "Ethanol –OH is protonated by H₂SO₄ to form C₂H₅OH₂⁺."},
            {"stage": "Transition", "title": "C–O & β-C–H cleavage", "description": "Water departs as a β-proton is abstracted."},
            {"stage": "Formation", "title": "C=C π-bond formation", "description": "A double bond forms between the two carbons."},
            {"stage": "Products", "title": "Ethene & water", "description": "Gaseous ethene and water are produced."},
        ],
        "scientific_references": ["McMurry — Organic Chemistry (Dehydration of Alcohols)"],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_med_propene_hbr",
        "key": "propene hydrobromination addition hbr bromopropane markovnikov c3h6",
        "aliases": ["propene_hbr", "propene_hydrobromination"],
        "reaction_name": "Hydrobromination of Propene",
        "difficulty": "medium",
        "equation": "C3H6 + HBr -> C3H7Br",
        "reaction_type": "Electrophilic Addition",
        "reaction_category": "Addition",
        "summary": "HBr adds across propene's double bond via Markovnikov regioselectivity to form 2-bromopropane.",
        "mechanism": "Protonation of the terminal alkene carbon yields the more stable secondary carbocation, followed by Br⁻ capture.",
        "reactants": ["Propene", "Hydrogen Bromide"],
        "products": ["2-Bromopropane"],
        "reagents": ["Hydrogen bromide (HBr)"],
        "catalysts": [],
        "catalyst": None,
        "solvents": ["Inert solvent or neat"],
        "conditions": ["No peroxide initiator (ionic Markovnikov path)", "Room temperature"],
        "temperature": "20–25 °C",
        "pressure": "1 atm",
        "coefficients": {"reactants": [1, 1], "products": [1]},
        "smiles": {"reactants": ["C=CC", "Br"], "products": ["CC(C)Br"]},
        "safety_notes": "HBr is corrosive and toxic; 2-bromopropane is volatile and harmful.",
        "bond_changes": {
            "broken_bonds": [
                {"bond": "H–Br", "from_element": "H", "to_element": "Br", "order": 1.0, "description": "H–Br cleaves heterolytically."},
            ],
            "formed_bonds": [
                {"bond": "C–H (terminal)", "from_element": "C", "to_element": "H", "order": 1.0, "description": "Proton attaches to the less substituted C1 carbon."},
                {"bond": "C–Br (secondary)", "from_element": "C", "to_element": "Br", "order": 1.0, "description": "Bromide attacks the more substituted C2 carbocation."},
            ],
            "changed_bond_orders": [
                {"bond": "C=C → C–C", "from_element": "C", "to_element": "C", "old_order": 2.0, "new_order": 1.0, "description": "Alkene C=C reduces to C–C."},
            ],
            "participating_atoms": [
                {"element": "C", "role": "C1 receives H; C2 receives Br (Markovnikov)"},
                {"element": "Br", "role": "Nucleophile forming C–Br bond"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "Alkene & HBr approach", "description": "Propene π electrons approach the polarized H–Br bond."},
            {"stage": "Transition", "title": "2° Carbocation intermediate", "description": "Protonation at C1 gives the more stable secondary isopropyl cation."},
            {"stage": "Formation", "title": "Bromide capture", "description": "Br⁻ attacks C2 to form the C–Br bond."},
            {"stage": "Products", "title": "2-Bromopropane", "description": "Markovnikov adduct 2-bromopropane is obtained."},
        ],
        "scientific_references": ["Clayden, Greeves & Warren — Organic Chemistry (Electrophilic Addition to Alkenes)"],
        "validation_status": "VALIDATED_CURATED",
    },
    {
        "reaction_id": "rxn_easy_co_oxidation",
        "key": "carbon monoxide oxidation oxygen carbon dioxide 2co o2 2co2",
        "aliases": ["carbon_monoxide_oxidation", "co_oxidation"],
        "reaction_name": "Carbon Monoxide Oxidation",
        "difficulty": "easy",
        "equation": "2CO + O2 -> 2CO2",
        "reaction_type": "Combustion / Oxidation",
        "reaction_category": "Oxidation",
        "summary": "Carbon monoxide is oxidized by oxygen to carbon dioxide, used in catalytic converters.",
        "mechanism": "CO and O₂ adsorb on a platinum/palladium catalyst or react at high temperature to form CO₂.",
        "reactants": ["Carbon Monoxide", "Oxygen"],
        "products": ["Carbon Dioxide"],
        "reagents": ["Oxygen gas (O₂)"],
        "catalysts": ["Platinum / Palladium (catalytic converter)"],
        "catalyst": "Platinum-group metals",
        "solvents": ["Gas phase"],
        "conditions": ["Ignition or Pt/Pd catalyst", "Exothermic"],
        "temperature": "200–600 °C (catalytic) / ignition",
        "pressure": "1 atm",
        "coefficients": {"reactants": [2, 1], "products": [2]},
        "smiles": {"reactants": ["[C-]#[O+]", "O=O"], "products": ["O=C=O"]},
        "safety_notes": "Carbon monoxide is acutely toxic and odorless; handle only in sealed fume-hood systems.",
        "bond_changes": {
            "broken_bonds": [
                {"bond": "O=O", "from_element": "O", "to_element": "O", "order": 2.0, "description": "O=O cleaves into surface/reactive oxygen atoms."},
            ],
            "formed_bonds": [
                {"bond": "C=O (×2)", "from_element": "C", "to_element": "O", "order": 2.0, "description": "Each CO gains a second oxygen to form linear O=C=O."},
            ],
            "changed_bond_orders": [
                {"bond": "C≡O → C=O", "from_element": "C", "to_element": "O", "old_order": 3.0, "new_order": 2.0, "description": "CO triple bond converts to C=O double bonds in CO₂."},
            ],
            "participating_atoms": [
                {"element": "C", "role": "Oxidized from +2 to +4"},
                {"element": "O", "role": "Oxidant reduced to -2"},
            ],
        },
        "mechanism_steps": [
            {"stage": "Reactants", "title": "CO & O₂ adsorption", "description": "Two CO molecules and one O₂ molecule bind on the catalyst or mix on ignition."},
            {"stage": "Transition", "title": "O=O dissociation", "description": "O₂ dissociates into reactive oxygen atoms."},
            {"stage": "Formation", "title": "C=O coupling", "description": "Each CO binds an oxygen atom to form linear CO₂."},
            {"stage": "Products", "title": "Two CO₂ molecules", "description": "Carbon dioxide is released."},
        ],
        "scientific_references": ["Ertl — Catalytic CO Oxidation on Platinum Surfaces"],
        "validation_status": "VALIDATED_CURATED",
    },
]

CURATED_REACTIONS_BY_ID: dict[str, dict[str, Any]] = {
    item["reaction_id"]: item for item in COMMON_REACTIONS
}
