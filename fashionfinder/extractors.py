"""Conservative extraction from supplied product HTML; no network access."""
import json
import math
from fashionfinder.materials import parse_main
from html.parser import HTMLParser
from decimal import Decimal, InvalidOperation

class StructuredData(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.buffer = []
        self.documents = []
        self.lines = []
        self.line = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script","style","template"):
            self.hidden += 1
        if tag in ("p","div","li","br","tr","section"):
            self.flush_line()
        if tag == "script" and dict(attrs).get("type","").lower() == "application/ld+json":
            self.active = True
            self.buffer = []
    def flush_line(self):
        if self.line:
            self.lines.append(" ".join(" ".join(self.line).split()))
            self.line = []
    def handle_data(self, data):
        if self.active:
            self.buffer.append(data)
        elif not self.hidden:
            self.line.append(data)
    def handle_endtag(self, tag):
        if tag in ("script","style","template"):
            self.hidden = max(0,self.hidden-1)
        if tag in ("p","div","li","tr","section"):
            self.flush_line()
        if tag == "script" and self.active:
            self.active = False
            try:
                self.documents.append(json.loads("".join(self.buffer)))
            except ValueError:
                pass

def walk(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)

def extract_product(html):
    parser = StructuredData()
    parser.feed(html)
    parser.close()
    parser.flush_line()
    products = [n for n in walk(parser.documents)
                if "Product" in ([n.get("@type")] if isinstance(n.get("@type"),str) else n.get("@type") or [])]
    if len(products) != 1:
        return None
    p = products[0]
    offers = p.get("offers")
    price = None
    if isinstance(offers, dict) and offers.get("priceCurrency") == "EUR":
        try:
            amount = Decimal(str(offers.get("price")))
            if amount.is_finite() and amount >= 0:
                price = float(amount)
                if not math.isfinite(price):
                    price = None
        except (InvalidOperation, ValueError, OverflowError):
            pass
    evidence = p.get("material")
    fibers, complete = parse_main(evidence)
    if not complete:
        valid = [(line, parse_main(line)[0]) for line in parser.lines if parse_main(line)[1]]
        if len(valid) == 1:
            evidence, fibers = valid[0]
            complete = True
    availability = offers.get("availability") if isinstance(offers,dict) else None
    stock = availability.rsplit("/",1)[-1] if isinstance(availability,str) else None
    size = p.get("size") if isinstance(p.get("size"),str) else None
    return {"title":p.get("name"),"image":p.get("image"),"price_eur":price,
            "price_evidence":offers if price is not None else None,
            "availability":stock,"size":size,"material_raw":evidence,"fibers":fibers if complete else None,"composition_complete":complete}
