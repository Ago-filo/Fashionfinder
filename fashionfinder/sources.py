"""Optional site-targeted queries, not store API integrations."""
STORES = {"Zalando":"zalando.it","COS":"cos.com","Massimo Dutti":"massimodutti.com","Uniqlo":"uniqlo.com","Mango":"mango.com","H&M":"hm.com","ARKET":"arket.com","ASOS":"asos.com","About You":"aboutyou.it","Yoox":"yoox.com","Vinted":"vinted.it","Vestiaire Collective":"vestiairecollective.com"}
MODES = {"Rapida":(30,10),"Bilanciata":(75,30),"Approfondita":(180,60)}
def targeted(queries, stores):
    if not queries:
        return []
    return list(dict.fromkeys([*queries,*(f"{queries[0]} site:{STORES[s]}" for s in stores if s in STORES)]))
