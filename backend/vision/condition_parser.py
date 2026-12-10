"""Parse textual reaction conditions (reagents, catalysts, solvents, temperature, pressure) from OCR."""

from __future__ import annotations

import re
from typing import Any


_CATALYST_PATTERNS: list[tuple[str, str]] = [
    (r"\bconc\.?\s*h2so4\b|\bh2so4\b|sulfuric\s+acid", "H2SO4 (sulfuric acid)"),
    (r"\bmno2\b|manganese\s+dioxide", "MnO2"),
    (r"\bpd/c\b|\bpd\b|palladium", "Pd catalyst"),
    (r"\bpt\b|platinum", "Pt catalyst"),
    (r"\bni\b|nickel|raney", "Ni catalyst"),
    (r"\bfe\b|iron\s+catalyst", "Fe catalyst"),
    (r"\bpcc\b", "PCC"),
    (r"\bal2o3\b|alumina", "Al2O3"),
    (r"\bnaoh\b|koh\b|base\s+cat", "Base catalyst (NaOH/KOH)"),
    (r"\bh\+|acid\s+cat", "Acid catalyst (H+)"),
]

_SOLVENT_PATTERNS: list[tuple[str, str]] = [
    (r"\baq\.?\b|aqueous|\bh2o\b|\bwater\b", "Water (aqueous)"),
    (r"\bethanol\b|\betoh\b|\bc2h5oh\b", "Ethanol"),
    (r"\bether\b|\bet2o\b|diethyl\s+ether", "Diethyl ether"),
    (r"\bdcm\b|\bch2cl2\b", "Dichloromethane (CH2Cl2)"),
    (r"\bethyl\s+acetate\b|\betoac\b", "Ethyl acetate"),
    (r"\bthf\b", "THF"),
]

_REAGENT_PATTERNS: list[tuple[str, str]] = [
    (r"\bhno3\b|nitric\s+acid", "HNO3"),
    (r"\bhcl\b|hydrochloric", "HCl"),
    (r"\bhbr\b", "HBr"),
    (r"\bnaoh\b", "NaOH"),
    (r"\bh2\b|hydrogen", "H2"),
    (r"\bo2\b|oxygen", "O2"),
    (r"\bk2cr2o7\b|kmno4\b|dichromate|permanganate", "Strong oxidant (K2Cr2O7/KMnO4)"),
    (r"maleic\s+anhydride", "Maleic anhydride"),
]


def parse_reaction_conditions(text: str) -> dict[str, Any]:
    """Extract reagents, catalysts, solvents, temperature, and pressure mentions from text."""
    raw = (text or "").strip()
    if not raw:
        return {
            "reagents": [],
            "catalysts": [],
            "solvents": [],
            "temperature": None,
            "pressure": None,
            "notes": [],
        }

    lowered = raw.lower()
    reagents: list[str] = []
    catalysts: list[str] = []
    solvents: list[str] = []
    notes: list[str] = []

    for pattern, label in _CATALYST_PATTERNS:
        if re.search(pattern, lowered) and label not in catalysts:
            catalysts.append(label)

    for pattern, label in _SOLVENT_PATTERNS:
        if re.search(pattern, lowered) and label not in solvents:
            solvents.append(label)

    for pattern, label in _REAGENT_PATTERNS:
        if re.search(pattern, lowered) and label not in reagents:
            reagents.append(label)

    temp_match = re.search(
        r"(-?\d+(?:\s*[-–]\s*\d+)?\s*°?\s*[CK]|room\s+temp(?:erature)?|reflux|heat(?:ing)?|Δ)",
        raw,
        flags=re.IGNORECASE,
    )
    temperature = temp_match.group(1).strip() if temp_match else None

    press_match = re.search(
        r"(\d+(?:\s*[-–]\s*\d+)?\s*(?:atm|bar|kpa|mpa|psi)|high\s+pressure)",
        raw,
        flags=re.IGNORECASE,
    )
    pressure = press_match.group(1).strip() if press_match else None

    if re.search(r"\bendo\b", lowered):
        notes.append("Endo stereoselectivity noted")
    if re.search(r"\bhv\b|\buv\b|light", lowered):
        notes.append("Photochemical / light")
    if re.search(r"electrolysis|electric", lowered):
        notes.append("Electrochemical energy input")

    return {
        "reagents": reagents,
        "catalysts": catalysts,
        "solvents": solvents,
        "temperature": temperature,
        "pressure": pressure,
        "notes": notes,
    }
