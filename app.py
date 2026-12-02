from urllib.parse import quote_plus
from io import BytesIO
from PIL import Image, ImageOps
from fashionfinder.images import image_url, download_image
from fashionfinder.embeddings import FashionSimilarity
from fashionfinder.ranking import score

import streamlit as st
from fashionfinder.vision import analyze, models
from fashionfinder.search import search
from fashionfinder.storage import Storage
from fashionfinder.pages import enrich
from fashionfinder.filters import Constraints, evaluate
from fashionfinder.preferences import parse_constraints
from fashionfinder.sources import STORES, MODES, targeted

st.set_page_config(page_title="Fashionfinder", page_icon="👕", layout="wide")
@st.cache_resource
def similarity_model():
    return FashionSimilarity()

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
st.caption("Ricerca visuale locale · risultati da verificare sulle schede originali")
mode = st.sidebar.selectbox("Profondità ricerca", list(MODES), index=1)
selected_stores = st.sidebar.multiselect("Negozi da cercare", list(STORES))
search_limit, verify_limit = MODES[mode]
model = st.sidebar.text_input("ID modello LM Studio (vuoto = primo modello caricato)")
searx = st.sidebar.text_input("URL SearXNG opzionale", "http://127.0.0.1:8080")
photo = st.file_uploader("Foto del capo", type=["jpg", "jpeg", "png", "webp"])
preferences = st.text_area("Istruzioni", "Almeno 70% lana, massimo 100 euro, niente acrilico.")
reference_bytes = None
if photo:
    try:
        with Image.open(photo) as original:
            if original.width * original.height > 25_000_000:
                raise ValueError("Immagine troppo grande")
            preview = ImageOps.exif_transpose(original).convert("RGB")
        preview.thumbnail((1600,1600))
        with st.expander("Ritaglia il capo (facoltativo)"):
            left,right = st.slider("Area orizzontale %",0,100,(0,100))
            top,bottom = st.slider("Area verticale %",0,100,(0,100))
        if left >= right or top >= bottom:
            raise ValueError("Ritaglio non valido")
        w,h = preview.size
        preview = preview.crop((int(w*left/100),int(h*top/100),max(1,int(w*right/100)),max(1,int(h*bottom/100))))
        buffer = BytesIO()
        preview.save(buffer,format="JPEG",quality=90)
        reference_bytes = buffer.getvalue()
        st.image(preview,width=250)
    except (OSError,ValueError) as exc:
        st.error(str(exc))
if st.button("Analizza foto", disabled=reference_bytes is None):
    try:
        st.session_state.pop("analysis", None)
        st.session_state.pop("reference", None)
        st.session_state.pop("ai_constraints", None)
        st.session_state.pop("candidates", None)
        st.session_state.pop("search_errors", None)
        st.session_state.pop("enriched", None)
        st.session_state.pop("visual_scores", None)
        st.session_state.pop("thumbnails", None)
        with st.spinner("Analisi locale..."):
            if not model:
                available = models()
                if len(available) != 1:
                    raise ValueError("Seleziona esplicitamente un modello vision in LM Studio.")
                model = available[0]
            st.session_state["analysis"] = analyze(BytesIO(reference_bytes), preferences, model)
            st.session_state["reference"] = reference_bytes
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
            candidates, errors = search(searx, targeted(queries, selected_stores), limit=search_limit)
        st.session_state["candidates"] = candidates
        st.session_state.pop("enriched", None)
        st.session_state["search_errors"] = errors
        st.session_state.pop("visual_scores", None)
        st.session_state.pop("thumbnails", None)
    for error in st.session_state.get("search_errors", []):
        st.warning(error)
    with st.expander("Candidati non verificati"):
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
    if st.session_state.get("candidates") and st.button(f"Verifica fino a {verify_limit} pagine consentite"):
        with st.spinner("Lettura schede prodotto..."):
            st.session_state["enriched"] = enrich(st.session_state["candidates"], limit=verify_limit)
    eligible = []
    rejected = []
    for item in st.session_state.get("enriched", []):
        p = item.get("product") or {}
        passed, reasons = evaluate(strict, p.get("price_eur"), p.get("fibers"), p.get("composition_complete", False))
        if passed and p:
            eligible.append(item)
        else:
            rejected.append((item["title"], reasons if p else [item.get("error") or "Scheda prodotto non riconosciuta"]))
    with st.expander(f"Esclusi o non verificati ({len(rejected)})"):
        for title, reasons in rejected:
            st.write(title)
            st.caption("; ".join(reasons))
    st.write(f"{len(eligible)} prodotti compatibili con i filtri attivi")
    if eligible and st.button("Confronta immagini con FashionCLIP"):
        try:
            with st.spinner("Confronto locale su CPU..."):
                engine = similarity_model()
                reference = Image.open(BytesIO(st.session_state["reference"])).convert("RGB")
                reference_vector = engine.encode([reference])
                scores, thumbs = {}, {}
                failures = 0
                progress = st.progress(0)
                for index, item in enumerate(eligible):
                    progress.progress((index+1)/len(eligible))
                    try:
                        url = image_url(item["product"])
                        if not url:
                            continue
                        im = download_image(url)
                        scores[item["url"]] = engine.compare_encoded(reference_vector,[im])[0]
                        thumbs[item["url"]] = im
                    except Exception:
                        failures += 1
                        continue
                progress.empty()
                if failures:
                    st.warning(f"{failures} immagini non elaborate.")
                st.session_state["visual_scores"] = scores
                st.session_state["thumbnails"] = thumbs
        except Exception as exc:
            st.error(f"FashionCLIP non disponibile: {exc}. Esegui installa_vision.bat.")
    scores = st.session_state.get("visual_scores", {})
    thumbs = st.session_state.get("thumbnails", {})
    visual_weight = st.slider("Peso somiglianza",0,100,60)
    material_weight = st.slider("Peso fibre naturali",0,100,25)
    price_weight = st.slider("Peso convenienza",0,100,15)
    weights = (visual_weight,material_weight,price_weight)
    def rank(item):
        p = item["product"]
        fibers = p.get("fibers")
        material = sum(fibers.get(k,0) for k in ("lana","cotone","lino","seta","cashmere")) if fibers else None
        price = p.get("price_eur")
        cap = strict.max_price_eur
        economy = max(0,100*(1-price/cap)) if price is not None and cap and cap>0 else None
        return score(scores.get(item["url"]),material,economy,weights) if sum(weights) else None
    ranked = [(rank(item),item) for item in eligible]
    ranked.sort(key=lambda pair: pair[0] if pair[0] is not None else -1,reverse=True)
    for value,item in ranked:
        p = item["product"]
        with st.container(border=True):
            if item["url"] in thumbs:
                st.image(thumbs[item["url"]],width=150)
            st.link_button(p.get("title") or item["title"], p["source_url"])
            st.write("Prezzo EUR:", p.get("price_eur") if p.get("price_eur") is not None else "Non verificato")
            st.write("Tessuto principale:", p.get("fibers") or "Non verificato")
            if p.get("composition_complete"):
                st.caption("Composizione dichiarata: " + str(p.get("material_raw")))
            if item["url"] in scores:
                st.write(f"Somiglianza visiva: {scores[item['url']]:.1f}/100")
            st.write(f"Ranking: {value:.1f}/100" if value is not None else "Ranking non disponibile: dati o budget mancanti")
            st.write("Disponibilità dichiarata:", p.get("availability") or "Non verificata")
            st.write("Taglia dichiarata:", p.get("size") or "Non verificata")
            st.caption("Fonte: scheda prodotto; controlla prezzo, taglia e disponibilità sul sito.")
