"""Validate structured AI suggestions before applying mandatory filters."""
from math import isfinite
from fashionfinder.filters import Constraints
from fashionfinder.materials import LOOKUP

def parse_constraints(data):
    if not isinstance(data, dict):
        raise ValueError("Vincoli non validi")
    def number(v, maximum=None):
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not isfinite(v) or v<0 or (maximum is not None and v>maximum):
            raise ValueError("Limite non valido")
        return float(v)
    def fibers(key):
        raw = data.get(key,{})
        if not isinstance(raw,dict):
            raise ValueError("Materiali non validi")
        result = {}
        for name,value in raw.items():
            canonical = LOOKUP.get(name.casefold())
            if not canonical or canonical in result:
                raise ValueError("Materiale sconosciuto o duplicato")
            result[canonical] = number(value,100)
        return result
    budget = data.get("max_price_eur")
    minimum,maximum = fibers("min_fibers"),fibers("max_fibers")
    if sum(minimum.values())>100 or any(v>maximum.get(k,100) for k,v in minimum.items()):
        raise ValueError("Vincoli incompatibili")
    return Constraints(None if budget is None else number(budget),minimum,maximum)
