"""Rank eligible candidates; missing visual evidence is not a similarity score."""
def score(visual, material, price, weights=(60,25,15)):
    values = (visual, material, price)
    if len(weights)!=3 or any(w<0 for w in weights) or not sum(weights):
        raise ValueError("Pesi non validi")
    if any(v is None and w>0 for v,w in zip(values,weights)):
        return None
    if any(v is not None and not 0<=v<=100 for v in values):
        raise ValueError("Punteggio non valido")
    return sum((v or 0)*w for v,w in zip(values,weights))/sum(weights)
