from urllib.parse import quote_plus

import streamlit as st
from fashionfinder.vision import analyze, models
from fashionfinder.search import search
from fashionfinder.storage import Storage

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
        st.session_state.pop("candidates", None)
        st.session_state.pop("search_errors", None)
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
        st.session_state["search_errors"] = errors
    for error in st.session_state.get("search_errors", []):
        st.warning(error)
    for item in st.session_state.get("candidates", []):
        st.link_button(item["title"], item["url"])
        st.caption("Prezzo e composizione non verificati")
        if st.button("Salva preferito", key="save_"+item["url"]):
            store.favorite(item["url"], item["title"])
            st.rerun()
