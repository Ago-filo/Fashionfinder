"""Conservative parsing of explicitly scoped main-fabric composition."""
import re
from decimal import Decimal

ALIASES = {
    "lana": ("lana", "wool", "wolle", "laine"),
    "cotone": ("cotone", "cotton", "baumwolle", "coton"),
    "cashmere": ("cashmere", "kaschmir", "cachemire"),
    "lino": ("lino", "linen", "leinen", "lin"),
    "poliestere": ("poliestere", "polyester"),
    "acrilico": ("acrilico", "acrylic", "acryl", "acrylique"),
    "poliammide": ("poliammide", "polyamide", "nylon"),
    "elastan": ("elastan", "elastane", "spandex", "elastam"),
    "viscosa": ("viscosa", "viscose", "viskose"),
    "seta": ("seta", "silk", "seide", "soie"),
}
LOOKUP = {alias: key for key, aliases in ALIASES.items() for alias in aliases}
TOKEN = re.compile(r"(\d+(?:[.,]\d+)?)\s*%\s*([a-zà-ÿ]+(?:\s+[a-zà-ÿ]+)*)", re.I)
MAIN = re.compile(r"^(?:tessuto principale|tessuto esterno|esterno|main fabric|shell|outer fabric|oberstoff|matière principale)\s*:\s*(.+)$", re.I)

def parse_main(text):
    """Return fibers and completeness only for an explicitly labelled section.
    Unrecognized fibers or ambiguous text invalidate the entire section.
    """
    if not isinstance(text, str):
        return {}, False
    sections = re.split(r"[;\n]+", text.strip())
    main = [m.group(1) for s in sections if (m := MAIN.fullmatch(s.strip()))]
    if len(main) != 1:
        return {}, False
    value = main[0].strip()
    parts = re.split(r",\s+(?=\d)|\s*/\s*|\s*\+\s*", value)
    totals = {}
    for part in parts:
        match = TOKEN.fullmatch(part.strip())
        if not match:
            return {}, False
        name = LOOKUP.get(match.group(2).casefold())
        if not name:
            return {}, False
        amount = Decimal(match.group(1).replace(",", "."))
        if not 0 <= amount <= 100:
            return {}, False
        totals[name] = totals.get(name, Decimal(0)) + amount
    if sum(totals.values()) != 100:
        return {}, False
    return {k: float(v) for k,v in totals.items()}, True
