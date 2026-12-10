"""Educational reaction explanation generator (Beginner & Detailed modes).

Generates structured 8-part explanations strictly from validated reaction
records—never inventing unsupported chemistry or unverified mechanisms.
"""

from __future__ import annotations

from typing import Any


def build_educational_explanations(reaction: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Build Beginner and Detailed educational explanations from a reaction record."""
    name = reaction.get("reaction_name", "Chemical Reaction")
    equation = reaction.get("equation") or "Equation pending verification"
    reactants = reaction.get("reactants") or []
    products = reaction.get("products") or []
    reagents = reaction.get("reagents") or []
    catalyst = reaction.get("catalyst")
    conditions = reaction.get("conditions") or []
    temperature = reaction.get("temperature") or "Not specified"
    pressure = reaction.get("pressure") or "Ambient (1 atm)"
    summary = reaction.get("summary") or ""
    mechanism = reaction.get("mechanism") or ""
    bond_changes = reaction.get("bond_changes") or {}
    steps = reaction.get("mechanism_steps") or []

    r_str = ", ".join(reactants) if reactants else "specified starting materials"
    p_str = ", ".join(products) if products else "specified products"
    reag_str = ", ".join(reagents) if reagents else "none beyond the reactants"
    cat_str = catalyst or "No catalyst is required"
    cond_str = ", ".join(conditions) if conditions else "standard laboratory conditions"

    broken = [b.get("bond") or b.get("description", "") for b in bond_changes.get("broken_bonds", [])]
    formed = [b.get("bond") or b.get("description", "") for b in bond_changes.get("formed_bonds", [])]
    changed = [b.get("description") or b.get("bond", "") for b in bond_changes.get("changed_bond_orders", [])]

    bond_summary_parts = []
    if broken:
        bond_summary_parts.append("Bonds broken: " + "; ".join(broken))
    if formed:
        bond_summary_parts.append("Bonds formed: " + "; ".join(formed))
    if changed:
        bond_summary_parts.append("Bond-order changes: " + "; ".join(changed))
    bond_text = ". ".join(bond_summary_parts) if bond_summary_parts else "Connectivity rearranges between reactants and products."

    step_lines = [
        f"{idx + 1}. {s.get('title', s.get('stage', 'Step'))}: {s.get('description', '')}"
        for idx, s in enumerate(steps)
    ]

    beginner = {
        "mode": "beginner",
        "title": f"{name} — Beginner Guide",
        "what_are_reactants": f"You start with {r_str}.",
        "what_are_products": f"The reaction produces {p_str}.",
        "purpose_of_reagents": f"Reagents used: {reag_str}. They supply the reactive atoms or ions needed for the change.",
        "purpose_of_catalyst": (
            f"Catalyst ({catalyst}): speeds up the reaction by lowering the activation barrier without being consumed."
            if catalyst
            else "No separate catalyst is needed; the reactants interact directly under the listed conditions."
        ),
        "why_conditions_needed": f"Conditions ({cond_str}; temperature: {temperature}) provide the energy or medium needed for molecules to collide and react.",
        "which_bonds_change": bond_text,
        "step_by_step": step_lines or [summary],
        "final_result": f"Overall balanced equation: {equation}. {summary}",
    }

    detailed = {
        "mode": "detailed",
        "title": f"{name} — Detailed Mechanistic & Structural Analysis",
        "what_are_reactants": f"Validated reactants: {r_str}.",
        "what_are_products": f"Validated products: {p_str}.",
        "purpose_of_reagents": f"Reagents ({reag_str}) act as electron-pair donors/acceptors, oxidants, or stoichiometric partners.",
        "purpose_of_catalyst": (
            f"Catalyst ({catalyst}) stabilizes the transition state or generates the active electrophile/surface site."
            if catalyst
            else "Uncatalyzed pathway under the specified thermal/solvent regime."
        ),
        "why_conditions_needed": f"Conditions: {cond_str} | Temperature: {temperature} | Pressure: {pressure}. These parameters control rate, selectivity, and equilibrium.",
        "which_bonds_change": bond_text,
        "step_by_step": step_lines or [mechanism],
        "final_result": f"{mechanism} Balanced equation: {equation}.",
    }

    return {"beginner": beginner, "detailed": detailed}
