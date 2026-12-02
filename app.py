from urllib.parse import quote_plus

import streamlit as st
from fashionfinder.vision import analyze, models
from fashionfinder.search import search
from fashionfinder.storage import Storage
from fashionfinder.pages import enrich
from fashionfinder.filters import Constraints, evaluate
from fashionfinder.preferences import parse_constraints

st.set_page_config(page_title="Fashionfinder", page_icon="👕")
st.title("Fashionfinder")
store = Storage()
with st.sidebar.expander("Preferiti"):
    for url, title in store.favorites():
        st.link_button(title, url)
        if st.button("Rimuovi", key="remove_"+url):
            store.remove(url)
            st.rerun()
with st.sidebar.expander("Cronologia"):
    for prefs, queries_json, created in store.history():
        st.caption(created)
        st.write(prefs)
st.caption("MVP: analisi locale e ricerca di candidati non verificati.")
model = st.sidebar.text_input("ID modello LM Studio (vuoto = primo modello caricato)")
searx = st.sidebar.text_input("URL SearXNG opzionale", "http://127.0.0.1:8080")
photo = st.file_uploader("Foto del capo", type=["jpg", "jpeg", "png", "webp"])
preferences = st.text_area("Istruzioni", "Almeno 70% lana, massimo 100 euro, niente acrilico.")
if photo:
    st.image(photo, width=250)
if st.button("Analizza e cerca", disabled=photo is None):
    try:
        st.session_state.pop("analysis", None)
        st.session_state.pop("ai_constraints", None)
        st.session_state.pop("candidates", None)
        st.session_state.pop("search_errors", None)
        st.session_state.pop("enriched", None)
        with st.spinner("Analisi locale..."):
            if not model:
                available = models()
                if len(available) != 1:
                    raise ValueError("Seleziona esplicitamente un modello vision in LM Studio.")
                model = available[0]
            photo.seek(0)
            st.session_state["analysis"] = analyze(photo, preferences, model)
            store.record(preferences, st.session_state["analysis"]["queries"])
    except Exception as exc:
        st.error(f"Analisi fallita: {exc}. Verifica server LM Studio e modello vision.")

if "analysis" in st.session_state:
    result = st.session_state["analysis"]
    st.write(result.get("description", ""))
    queries = [q for q in result.get("queries", []) if isinstance(q, str)][:5]
    st.subheader("Ricerche suggerite")
    for q in queries:
        st.link_button(q, "https://www.google.com/search?tbm=shop&q=" + quote_plus(q))
    if searx and st.button("Recupera candidati da SearXNG"):
        with st.spinner("Ricerca parallela..."):
            candidates, errors = search(searx, queries)
        st.session_state["candidates"] = candidates
        st.session_state.pop("enriched", None)
        st.session_state["search_errors"] = errors
    for error in st.session_state.get("search_errors", []):
        st.warning(error)
    for item in st.session_state.get("candidates", []):
        st.link_button(item["title"], item["url"])
        st.caption("Prezzo e composizione non verificati")
        if st.button("Salva preferito", key="save_"+item["url"]):
            store.favorite(item["url"], item["title"])
            st.rerun()

    st.subheader("Verifica prodotti")
    suggested = None
    if "constraints" in result:
        try:
            suggested = parse_constraints(result["constraints"])
            st.write("Vincoli suggeriti dall’AI:", result["constraints"])
        except ValueError as exc:
            st.warning(str(exc))
    use_suggested = st.checkbox("Applica i vincoli AI mostrati sopra", disabled=suggested is None, key="ai_constraints")
    budget = st.number_input("Prezzo massimo EUR (0 = nessun limite)", min_value=0.0, value=0.0)
    wool = st.slider("Lana minima %", 0, 100, 0)
    cotton = st.slider("Cotone minimo %", 0, 100, 0)
    no_acrylic = st.checkbox("Escludi acrilico nel tessuto principale")
    strict = Constraints(budget or None, {k:v for k,v in {"lana":wool,"cotone":cotton}.items() if v}, {"acrilico":0} if no_acrylic else {})
    if use_suggested and suggested is not None:
        strict = suggested
        st.caption("Vincoli AI confermati: sostituiscono i controlli manuali.")
    else:
        st.caption("Sono attivi soltanto i filtri manuali.")
    if st.session_state.get("candidates") and st.button("Verifica prime 20 pagine consentite"):
        with st.spinner("Lettura schede prodotto..."):
            st.session_state["enriched"] = enrich(st.session_state["candidates"])
    for item in st.session_state.get("enriched", []):
        p = item.get("product") or {}
        passed, reasons = evaluate(strict, p.get("price_eur"), p.get("fibers"), p.get("composition_complete", False))
        if not passed or not p:
            continue
        st.link_button(p.get("title") or item["title"], p["source_url"])
        st.write("Prezzo EUR:", p.get("price_eur") if p.get("price_eur") is not None else "Non verificato")
        st.write("Tessuto principale:", p.get("fibers") or "Non verificato")
        st.caption("Fonte: dati dichiarati nella scheda, disponibilità non verificata.")
