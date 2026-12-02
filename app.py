import base64
import io
import json
from urllib.parse import quote_plus, urlparse

import requests
import streamlit as st
from PIL import Image

st.set_page_config(page_title="Fashionfinder", page_icon="👕")
st.title("Fashionfinder")
st.caption("MVP: analisi locale e ricerca di candidati non verificati.")
endpoint = "http://127.0.0.1:1234/v1"
model = st.sidebar.text_input("ID modello LM Studio (vuoto = primo modello caricato)")
searx = st.sidebar.text_input("URL SearXNG opzionale")
photo = st.file_uploader("Foto del capo", type=["jpg", "jpeg", "png", "webp"])
preferences = st.text_area("Istruzioni", "Almeno 70% lana, massimo 100 euro, niente acrilico.")
if photo:
    st.image(photo, width=250)
if st.button("Analizza e cerca", disabled=photo is None):
    try:
        with Image.open(photo) as img:
            img.thumbnail((1024, 1024))
            buf = io.BytesIO()
            img.convert("RGB").save(buf, format="JPEG")
        encoded = base64.b64encode(buf.getvalue()).decode()
        with st.spinner("Analisi locale..."):
            if not model:
                response = requests.get(endpoint + "/models", timeout=10)
                response.raise_for_status()
                model = response.json()["data"][0]["id"]
            response = requests.post(endpoint + "/chat/completions", json={
                "model": model, "temperature": 0.2, "max_tokens": 700,
                "messages": [
                    {"role": "system", "content": "Sei un assistente di ricerca moda. Non dedurre composizioni dalla foto. Restituisci solo JSON con description (stringa) e queries (lista di 3-5 query shopping brevi, italiano e inglese, senza dati personali)."},
                    {"role": "user", "content": [
                        {"type": "text", "text": preferences},
                        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + encoded}}
                    ]}
                ]}, timeout=180)
            response.raise_for_status()
            raw = response.json()["choices"][0]["message"]["content"].strip()
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
            result = json.loads(raw)
            st.session_state["analysis"] = result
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
