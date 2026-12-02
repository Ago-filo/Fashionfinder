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

st.set_page_config(page_title="Fashionfinder", layout="wide", initial_sidebar_state="collapsed")
st.markdown(
    """
    <style>
    [data-testid="stMainBlockContainer"] {max-width: 76rem;}
    .st-key-ff_intro {border-bottom: 1px solid rgba(115, 115, 115, .34); padding-bottom: 1rem;}
    .st-key-ff_intro h1 {font-family: Georgia, serif; font-weight: 400;
        font-size: clamp(2.4rem, 6vw, 4.4rem); line-height: 1.02; letter-spacing: -.035em;}
    .st-key-ff_intro h1 a {display: none;}
    .st-key-ff_workbench [data-testid="stFileUploaderDropzone"] {
        border: 1px dashed rgba(115, 115, 115, .75); border-radius: .3rem;
        min-height: 6rem;
    }
    .st-key-ff_workbench [data-testid="stFileUploaderDropzoneInstructions"] {display: none;}
    .st-key-ff_workbench button[kind="primary"] {border-radius: .3rem;}
    .st-key-ff_action [data-testid="stButton"] {display: flex; justify-content: flex-end;}
    .st-key-ff_results [data-testid="stText"] {white-space: normal; overflow-wrap: anywhere;}
    @media (max-width: 680px) {
        :is(.st-key-ff_workbench, .st-key-ff_results) [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap;
        }
        :is(.st-key-ff_workbench, .st-key-ff_results) [data-testid="stColumn"] {
            flex: 1 1 100%; min-width: 0;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def similarity_model():
    return FashionSimilarity()


with st.container(key="ff_intro"):
    st.caption("FASHIONFINDER / RICERCA PER IMMAGINI")
    st.title("Trova un capo simile.")
    st.write("Parti da una foto. Cerca capi simili e confronta prezzo e tessuto dichiarati dai negozi.")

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
with st.sidebar.expander("Impostazioni avanzate"):
    mode = st.selectbox("Profondità ricerca", list(MODES), index=1)
    selected_stores = st.multiselect("Negozi da cercare", list(STORES))
    model = st.text_input("ID modello LM Studio (vuoto = primo modello caricato)")
    searx = st.text_input("URL SearXNG opzionale", "http://127.0.0.1:8080")
search_limit, verify_limit = MODES[mode]

with st.container(key="ff_workbench"):
    photo_col, filters_col = st.columns(2, gap="large")
    with photo_col:
        st.subheader("Foto di riferimento")
        st.caption("Trascina un JPG, PNG o WebP, oppure seleziona un file.")
        photo = st.file_uploader("Foto del capo", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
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
        st.caption("L’analisi della foto avviene in locale.")
    with filters_col:
        st.subheader("Budget e materiali")
        st.caption("Regola i filtri che le schede prodotto devono rispettare.")
        budget = st.number_input("Prezzo massimo (€)", min_value=0.0, value=None, placeholder="Nessun limite")
        wool = st.slider("Lana minima %", 0, 100, 0)
        cotton = st.slider("Cotone minimo %", 0, 100, 0)
        no_acrylic = st.checkbox("Escludi l’acrilico dal tessuto esterno")
        strict = Constraints(
            budget or None,
            {fiber: pct for fiber, pct in {"lana": wool, "cotone": cotton}.items() if pct},
            {"acrilico": 0} if no_acrylic else {},
        )
        with st.expander("Aggiungi indicazioni per la ricerca"):
            preferences = st.text_area(
                "Indicazioni",
                placeholder="Es. cappotto cammello, doppiopetto, senza cintura",
            )
    with st.container(key="ff_action"):
        analyze_clicked = st.button("Analizza la foto", disabled=reference_bytes is None, type="primary")

if analyze_clicked:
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
    st.divider()
    st.subheader("Ricerca nei negozi")
    st.write(result.get("description", ""))
    queries = [q for q in result.get("queries", []) if isinstance(q, str)][:5]
    with st.expander("Ricerche suggerite"):
        for q in queries:
            st.link_button(q, "https://www.google.com/search?tbm=shop&q=" + quote_plus(q))
    if searx and st.button("Cerca nei negozi"):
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

    st.subheader("Verifica le schede prodotto")
    suggested = None
    if "constraints" in result:
        try:
            suggested = parse_constraints(result["constraints"])
            with st.expander("Filtri suggeriti dalle indicazioni"):
                st.write(result["constraints"])
        except ValueError as exc:
            st.warning(str(exc))
    use_suggested = st.checkbox("Usa i filtri suggeriti al posto di quelli manuali", disabled=suggested is None, key="ai_constraints")
    if use_suggested and suggested is not None:
        strict = suggested
        st.caption("Sono attivi i filtri suggeriti.")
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
    if "enriched" in st.session_state:
        st.subheader("Risultati")
    if eligible and st.button("Ordina per somiglianza visiva"):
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
    if eligible:
        with st.sidebar.expander("Ordinamento dei risultati"):
            visual_weight = st.slider("Peso somiglianza",0,100,60, key="ff_visual_weight")
            material_weight = st.slider("Peso fibre naturali",0,100,25, key="ff_material_weight")
            price_weight = st.slider("Peso convenienza",0,100,15, key="ff_price_weight")
    else:
        visual_weight, material_weight, price_weight = 60, 25, 15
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
    def render_products(entries):
        for index in range(0, len(entries), 2):
            for column, (value, item) in zip(st.columns(2), entries[index:index + 2]):
                with column.container(border=True):
                    p = item["product"]
                    if item["url"] in thumbs:
                        st.image(thumbs[item["url"]], use_container_width=True)
                    st.text(p.get("title") or item["title"])

                    price = p.get("price_eur")
                    price_label = f"{price:.2f} €".replace(".", ",") if price is not None else "Prezzo non verificato"
                    fibers = p.get("fibers") or {}
                    material = ", ".join(f"{pct:g}% {fiber}" for fiber, pct in fibers.items())
                    if not p.get("composition_complete") or not material:
                        material = "Composizione non verificata"
                    st.text(f"{price_label} · {material}")
                    if p.get("composition_complete") and p.get("material_raw"):
                        st.caption("Tessuto principale: " + str(p["material_raw"]))
                    if item["url"] in scores:
                        st.caption(f"Somiglianza visiva: {scores[item['url']]:.0f}/100")

                    st.link_button("Apri la scheda originale", p["source_url"])
                    with st.expander("Dettagli della verifica"):
                        st.text("Disponibilità dichiarata: " + str(p.get("availability") or "Non verificata"))
                        st.text("Taglia dichiarata: " + str(p.get("size") or "Non verificata"))
                        if value is not None:
                            st.caption(f"Punteggio complessivo: {value:.1f}/100")
                        st.caption("Fonte: scheda del negozio. Ricontrolla prezzo, taglia e disponibilità prima di acquistare.")

    if "enriched" in st.session_state:
        verified, partial = [], []
        for value, item in ranked:
            product = item["product"]
            has_details = (
                product.get("price_eur") is not None
                and product.get("composition_complete")
                and product.get("fibers")
            )
            (verified if has_details else partial).append((value, item))
        with st.container(key="ff_results"):
            if verified:
                st.write(f"Compatibili con prezzo e composizione verificati: {len(verified)}")
                render_products(verified)
            elif partial:
                st.info("Nessun risultato ha sia prezzo sia composizione verificati.")
            else:
                st.info("Nessun risultato rispetta i filtri attivi.")
            if partial:
                with st.expander(f"Schede con dati mancanti ({len(partial)})"):
                    render_products(partial)

    if rejected:
        with st.expander(f"Esclusi o non verificati ({len(rejected)})"):
            for title, reasons in rejected:
                st.text(title)
                st.caption("; ".join(reasons))
