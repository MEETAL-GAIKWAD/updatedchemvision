"""
Known reaction library for ChemVision AI.

Each entry has:
  key          – space-separated terms used for text matching (OCR + filename)
  aliases      – additional filename patterns that map to this reaction
  coefficients – stoichiometric coefficients (reactants / products, same order as smiles)
  mol_weights  – approximate molecular weights (reactants then products, same order as smiles)
  plus all the display fields
"""

COMMON_REACTIONS = [
    {
        "key": "methane combustion ch4 o2 co2 h2o natural gas",
        "aliases": ["methane", "ch4", "natural_gas", "combustion_methane"],
        "reaction_name": "Methane Combustion",
        "equation": "CH4 + 2O2 -> CO2 + 2H2O",
        "reaction_type": "Combustion",
        "summary": (
            "Methane burns in oxygen to produce carbon dioxide and water, "
            "releasing energy as heat and light."
        ),
        "mechanism": (
            "Combustion proceeds through radical chain steps at high temperature. "
            "The overall balanced equation conserves atoms and charge."
        ),
        "reactants": ["Methane", "Oxygen"],
        "products": ["Carbon Dioxide", "Water"],
        "coefficients": {"reactants": [1, 2], "products": [1, 2]},
        "conditions": ["Ignition source", "Oxygen-rich environment", "Exothermic"],
        "catalyst": None,
        "temperature": "High temperature / ignition",
        "safety_notes": (
            "Methane is highly flammable. Avoid leaks and open flames "
            "outside controlled laboratory settings."
        ),
        "smiles": {"reactants": ["C", "O=O"], "products": ["O=C=O", "O"]},
    },
    {
        "key": "hydrogen combustion h2 o2 water formation h2o synthesis",
        "aliases": ["hydrogen", "h2", "water_formation", "hydrogen_combustion"],
        "reaction_name": "Hydrogen Combustion",
        "equation": "2H2 + O2 -> 2H2O",
        "reaction_type": "Synthesis / Combustion",
        "summary": (
            "Hydrogen reacts with oxygen to form water, releasing a large "
            "amount of heat. Used in fuel cells and rocket propulsion."
        ),
        "mechanism": (
            "Bonds in H₂ and O₂ break homolytically; new O–H bonds form. "
            "This educational model does not simulate radical chain kinetics."
        ),
        "reactants": ["Hydrogen", "Oxygen"],
        "products": ["Water"],
        "coefficients": {"reactants": [2, 1], "products": [2]},
        "conditions": ["Ignition source", "Oxygen-rich environment", "Exothermic"],
        "catalyst": None,
        "temperature": "Ignition required",
        "safety_notes": (
            "Hydrogen–oxygen mixtures are explosive. "
            "Use only in controlled laboratory demonstrations."
        ),
        "smiles": {"reactants": ["[H][H]", "O=O"], "products": ["O"]},
    },
    {
        "key": "acid base neutralization hcl naoh nacl sodium chloride salt water",
        "aliases": ["hcl_naoh", "acid_base", "neutralization", "hcl", "naoh"],
        "reaction_name": "Acid–Base Neutralization",
        "equation": "HCl + NaOH -> NaCl + H2O",
        "reaction_type": "Neutralization",
        "summary": (
            "Hydrochloric acid and sodium hydroxide react to form sodium "
            "chloride (table salt) and water. A classic neutralization."
        ),
        "mechanism": (
            "H⁺ ions from the acid combine with OH⁻ ions from the base "
            "to form water; Na⁺ and Cl⁻ remain as spectator ions."
        ),
        "reactants": ["Hydrochloric Acid", "Sodium Hydroxide"],
        "products": ["Sodium Chloride", "Water"],
        "coefficients": {"reactants": [1, 1], "products": [1, 1]},
        "conditions": ["Aqueous solution", "Room temperature"],
        "catalyst": None,
        "temperature": "Room temperature",
        "safety_notes": (
            "Strong acids and bases are corrosive. "
            "Wear gloves and eye protection when handling."
        ),
        "smiles": {
            "reactants": ["Cl", "[Na+].[OH-]"],
            "products": ["[Na+].[Cl-]", "O"],
        },
    },
    {
        "key": "esterification acetic acid ethanol ethyl acetate fischer",
        "aliases": ["esterification", "ethyl_acetate", "fischer", "acetic_acid_ethanol"],
        "reaction_name": "Fischer Esterification",
        "equation": "CH3COOH + C2H5OH -> CH3COOC2H5 + H2O",
        "reaction_type": "Esterification",
        "summary": (
            "Acetic acid and ethanol form ethyl acetate and water under "
            "acid-catalysed conditions (Fischer esterification)."
        ),
        "mechanism": (
            "A carboxylic acid reacts with an alcohol through acid-catalysed "
            "nucleophilic acyl substitution at the carbonyl carbon."
        ),
        "reactants": ["Acetic Acid", "Ethanol"],
        "products": ["Ethyl Acetate", "Water"],
        "coefficients": {"reactants": [1, 1], "products": [1, 1]},
        "conditions": ["Acid catalyst", "Reflux", "Equilibrium reaction"],
        "catalyst": "Sulfuric acid (trace)",
        "temperature": "Warm / reflux (~78 °C)",
        "safety_notes": (
            "Ethyl acetate and ethanol are flammable. "
            "Concentrated acids are corrosive."
        ),
        "smiles": {
            "reactants": ["CC(=O)O", "CCO"],
            "products": ["CC(=O)OCC", "O"],
        },
    },
    {
        "key": "ethanol oxidation acetic acid alcohol oxygen",
        "aliases": ["ethanol_oxidation", "alcohol_oxidation"],
        "reaction_name": "Ethanol Oxidation",
        "equation": "C2H5OH + O2 -> CH3COOH + H2O",
        "reaction_type": "Oxidation",
        "summary": (
            "Ethanol is oxidised to acetic acid by oxygen under suitable "
            "conditions, passing through an aldehyde intermediate."
        ),
        "mechanism": (
            "The alcohol is first oxidised to acetaldehyde (ethanal), then "
            "further oxidised to acetic acid."
        ),
        "reactants": ["Ethanol", "Oxygen"],
        "products": ["Acetic Acid", "Water"],
        "coefficients": {"reactants": [1, 1], "products": [1, 1]},
        "conditions": ["Oxidising reagent", "Acidic conditions"],
        "catalyst": None,
        "temperature": "Depends on oxidising agent",
        "safety_notes": (
            "Many oxidisers are hazardous. Follow reagent-specific safety guidance."
        ),
        "smiles": {"reactants": ["CCO", "O=O"], "products": ["CC(=O)O", "O"]},
    },
    {
        "key": "decomposition water electrolysis hydrogen oxygen",
        "aliases": ["electrolysis", "water_decomposition", "water_electrolysis"],
        "reaction_name": "Water Electrolysis",
        "equation": "2H2O -> 2H2 + O2",
        "reaction_type": "Decomposition",
        "summary": (
            "Water is split into hydrogen and oxygen gases by passing "
            "an electric current through it."
        ),
        "mechanism": (
            "At the cathode, water is reduced to hydrogen gas. "
            "At the anode, water is oxidised to oxygen gas."
        ),
        "reactants": ["Water"],
        "products": ["Hydrogen", "Oxygen"],
        "coefficients": {"reactants": [2], "products": [2, 1]},
        "conditions": ["Electric current", "Aqueous solution"],
        "catalyst": None,
        "temperature": "Room temperature",
        "safety_notes": (
            "Hydrogen and oxygen produced together form an explosive mixture. "
            "Ensure adequate ventilation."
        ),
        "smiles": {"reactants": ["O"], "products": ["[H][H]", "O=O"]},
    },
    {
        "key": "haber bosch ammonia nitrogen hydrogen synthesis",
        "aliases": ["haber", "haber_bosch", "ammonia_synthesis"],
        "reaction_name": "Haber–Bosch Ammonia Synthesis",
        "equation": "N2 + 3H2 -> 2NH3",
        "reaction_type": "Synthesis",
        "summary": "Nitrogen and hydrogen form ammonia in the Haber–Bosch process.",
        "mechanism": "Nitrogen and hydrogen adsorb on an iron-based catalyst surface and form ammonia.",
        "reactants": ["Nitrogen", "Hydrogen"],
        "products": ["Ammonia"],
        "coefficients": {"reactants": [1, 3], "products": [2]},
        "conditions": ["Iron catalyst", "High pressure", "Elevated temperature"],
        "catalyst": "Iron-based catalyst",
        "temperature": "Approximately 400–500 °C (industrial range)",
        "safety_notes": "Ammonia is toxic; high-pressure hydrogen systems require specialist controls.",
        "smiles": {"reactants": ["N#N", "[H][H]"], "products": ["N"]},
    },
    {
        "key": "hydrogen peroxide decomposition water oxygen",
        "aliases": ["hydrogen_peroxide", "peroxide_decomposition", "h2o2"],
        "reaction_name": "Hydrogen Peroxide Decomposition",
        "equation": "2H2O2 -> 2H2O + O2",
        "reaction_type": "Decomposition",
        "summary": "Hydrogen peroxide decomposes into water and oxygen gas.",
        "mechanism": "The overall decomposition is accelerated by catalysts such as manganese dioxide.",
        "reactants": ["Hydrogen Peroxide"],
        "products": ["Water", "Oxygen"],
        "coefficients": {"reactants": [2], "products": [2, 1]},
        "conditions": ["Catalyst may be used", "Oxygen gas evolves"],
        "catalyst": "Manganese dioxide (optional)",
        "temperature": "Room temperature or mild warming",
        "safety_notes": "Concentrated hydrogen peroxide is corrosive and a strong oxidizer.",
        "smiles": {"reactants": ["[H]OO[H]"], "products": ["O", "O=O"]},
    },
    {
        "key": "ethene hydrogenation ethylene ethane addition hydrogen",
        "aliases": ["ethene_hydrogenation", "ethylene_hydrogenation"],
        "reaction_name": "Ethene Hydrogenation",
        "equation": "C2H4 + H2 -> C2H6",
        "reaction_type": "Addition / Hydrogenation",
        "summary": "Hydrogen adds across the carbon–carbon double bond of ethene to form ethane.",
        "mechanism": "Hydrogen and ethene adsorb on a metal catalyst surface; the double bond is reduced.",
        "reactants": ["Ethene", "Hydrogen"],
        "products": ["Ethane"],
        "coefficients": {"reactants": [1, 1], "products": [1]},
        "conditions": ["Nickel, platinum, or palladium catalyst"],
        "catalyst": "Nickel, platinum, or palladium",
        "temperature": "Mild heating may be used",
        "safety_notes": "Hydrogen is flammable; use appropriate ventilation and ignition controls.",
        "smiles": {"reactants": ["C=C", "[H][H]"], "products": ["CC"]},
    },
    {
        "key": "ethanol dehydration ethene ethylene elimination",
        "aliases": ["ethanol_dehydration", "ethene_from_ethanol"],
        "reaction_name": "Ethanol Dehydration",
        "equation": "C2H5OH -> C2H4 + H2O",
        "reaction_type": "Elimination",
        "summary": "Ethanol loses water to form ethene when heated with a suitable acid catalyst.",
        "mechanism": "Acid-catalysed elimination removes water and forms a carbon–carbon double bond.",
        "reactants": ["Ethanol"],
        "products": ["Ethene", "Water"],
        "coefficients": {"reactants": [1], "products": [1, 1]},
        "conditions": ["Concentrated acid catalyst", "Heating"],
        "catalyst": "Concentrated sulfuric acid or alumina",
        "temperature": "Elevated temperature",
        "safety_notes": "Hot concentrated acids are corrosive; ethene is flammable.",
        "smiles": {"reactants": ["CCO"], "products": ["C=C", "O"]},
    },
    {
        "key": "propene hydrobromination addition hbr bromopropane",
        "aliases": ["propene_hbr", "propene_hydrobromination"],
        "reaction_name": "Hydrobromination of Propene",
        "equation": "C3H6 + HBr -> C3H7Br",
        "reaction_type": "Addition",
        "summary": "Hydrogen bromide adds across propene's double bond; the usual Markovnikov product is 2-bromopropane.",
        "mechanism": "The alkene undergoes electrophilic addition; regioselectivity depends on reaction conditions.",
        "reactants": ["Propene", "Hydrogen Bromide"],
        "products": ["2-Bromopropane"],
        "coefficients": {"reactants": [1, 1], "products": [1]},
        "conditions": ["Hydrogen bromide", "No peroxide initiator"],
        "catalyst": None,
        "temperature": "Room temperature",
        "safety_notes": "Hydrogen bromide is corrosive; 2-bromopropane is harmful and volatile.",
        "smiles": {"reactants": ["C=CC", "Br"], "products": ["CC(C)Br"]},
    },
    {
        "key": "carbon monoxide oxidation oxygen carbon dioxide",
        "aliases": ["carbon_monoxide_oxidation", "co_oxidation"],
        "reaction_name": "Carbon Monoxide Oxidation",
        "equation": "2CO + O2 -> 2CO2",
        "reaction_type": "Combustion / Oxidation",
        "summary": "Carbon monoxide reacts with oxygen to form carbon dioxide.",
        "mechanism": "This is the balanced overall oxidation of carbon monoxide.",
        "reactants": ["Carbon Monoxide", "Oxygen"],
        "products": ["Carbon Dioxide"],
        "coefficients": {"reactants": [2, 1], "products": [2]},
        "conditions": ["Ignition or suitable catalyst", "Exothermic"],
        "catalyst": "May be catalysed by platinum-group metals",
        "temperature": "Depends on catalyst and conditions",
        "safety_notes": "Carbon monoxide is acutely toxic; never demonstrate outside a controlled lab.",
        "smiles": {"reactants": ["[C-]#[O+]", "O=O"], "products": ["O=C=O"]},
    },
]
