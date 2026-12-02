"""Conservative extraction from supplied product HTML; no network access."""
import json
from fashionfinder.materials import parse_main
from html.parser import HTMLParser
from decimal import Decimal, InvalidOperation

class StructuredData(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.buffer = []
        self.documents = []
    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type","").lower() == "application/ld+json":
            self.active = True
            self.buffer = []
    def handle_data(self, data):
        if self.active:
            self.buffer.append(data)
    def handle_endtag(self, tag):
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
        except (InvalidOperation, ValueError, OverflowError):
            pass
    fibers, complete = parse_main(p.get("material"))
    availability = offers.get("availability") if isinstance(offers,dict) else None
    stock = availability.rsplit("/",1)[-1] if isinstance(availability,str) else None
    size = p.get("size") if isinstance(p.get("size"),str) else None
    return {"title":p.get("name"),"image":p.get("image"),"price_eur":price,
            "price_evidence":offers if price is not None else None,
            "availability":stock,"size":size,"material_raw":p.get("material"),"fibers":fibers if complete else None,"composition_complete":complete}
