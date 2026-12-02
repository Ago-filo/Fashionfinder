from urllib.parse import quote_plus, urlparse

import requests
import streamlit as st
from fashionfinder.vision import analyze, models

st.set_page_config(page_title="Fashionfinder", page_icon="👕")
st.title("Fashionfinder")
st.caption("MVP: analisi locale e ricerca di candidati non verificati.")
model = st.sidebar.text_input("ID modello LM Studio (vuoto = primo modello caricato)")
searx = st.sidebar.text_input("URL SearXNG opzionale")
photo = st.file_uploader("Foto del capo", type=["jpg", "jpeg", "png", "webp"])
preferences = st.text_area("Istruzioni", "Almeno 70% lana, massimo 100 euro, niente acrilico.")
if photo:
    st.image(photo, width=250)
if st.button("Analizza e cerca", disabled=photo is None):
    try:
        st.session_state.pop("analysis", None)
        with st.spinner("Analisi locale..."):
            if not model:
                available = models()
                if len(available) != 1:
                    raise ValueError("Seleziona esplicitamente un modello vision in LM Studio.")
                model = available[0]
            photo.seek(0)
            st.session_state["analysis"] = analyze(photo, preferences, model)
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
        seen = set()
        for q in queries:
            try:
                response = requests.get(searx.rstrip("/") + "/search", params={"q": q, "format": "json"}, timeout=20)
                response.raise_for_status()
                for item in response.json().get("results", [])[:15]:
                    url = item.get("url", "")
                    if urlparse(url).scheme not in ("http", "https") or url in seen:
                        continue
                    seen.add(url)
                    st.link_button(item.get("title") or url, url)
                    st.caption("Prezzo e composizione non verificati")
            except (requests.RequestException, ValueError) as exc:
                st.warning(f"Ricerca non disponibile: {exc}")
