"""Strict numeric filters. Unknown evidence never passes an active constraint."""
from dataclasses import dataclass, field
from math import isfinite

@dataclass
class Constraints:
    max_price_eur: float | None = None
    min_fibers: dict[str, float] = field(default_factory=dict)
    max_fibers: dict[str, float] = field(default_factory=dict)

def valid_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and isfinite(value)

def evaluate(constraints, price_eur=None, fibers=None, composition_complete=False):
    """Return (passed, reasons); fibers refer only to verified main fabric."""
    reasons = []
    if constraints.max_price_eur is not None:
        if not valid_number(price_eur) or price_eur < 0:
            reasons.append("Prezzo EUR non verificato")
        elif price_eur > constraints.max_price_eur:
            reasons.append("Prezzo oltre budget")
    fibers = fibers or {}
    for bounds, minimum in ((constraints.min_fibers, True), (constraints.max_fibers, False)):
        for name, limit in bounds.items():
            value = fibers.get(name, 0 if composition_complete else None)
            if not valid_number(value) or not 0 <= value <= 100:
                reasons.append(f"{name}: composizione non verificata")
            elif (minimum and value < limit) or (not minimum and value > limit):
                reasons.append(f"{name}: limite non rispettato")
    return not reasons, reasons
