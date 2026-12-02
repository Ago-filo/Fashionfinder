"""Local LM Studio client; no external image transmission."""
import base64
import io
import json
import requests
from PIL import Image

BASE_URL = "http://127.0.0.1:1234/v1"

def models():
    with requests.Session() as session:
        session.trust_env = False
        response = session.get(BASE_URL + "/models", timeout=10, allow_redirects=False)
    if response.status_code != 200:
        raise ValueError("Server locale non disponibile")
    response.raise_for_status()
    return [m["id"] for m in response.json()["data"]]

def parse_analysis(raw):
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("description"), str):
        raise ValueError("Descrizione non valida")
    queries = data.get("queries")
    if not isinstance(queries, list) or not all(isinstance(q, str) for q in queries):
        raise ValueError("Query non valide")
    data["queries"] = list(dict.fromkeys(q.strip() for q in queries if q.strip()))[:5]
    if not data["queries"]:
        raise ValueError("Nessuna query generata")
    return data

def analyze(photo, preferences, model):
    with Image.open(photo) as image:
        image.thumbnail((1024, 1024))
        buffer = io.BytesIO()
        image.convert("RGB").save(buffer, format="JPEG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    with requests.Session() as session:
        session.trust_env = False
        response = session.post(BASE_URL + "/chat/completions", timeout=(10, 180), allow_redirects=False, json={
        "model": model, "temperature": 0.1, "max_tokens": 900,
        "messages": [
            {"role": "system", "content": "Analizza il capo visibile. Non dedurre composizioni dalla foto. Restituisci solo JSON: description (stringa), queries (3-5 query shopping in italiano e inglese, senza dati personali), constraints (oggetto con max_price_eur numero o null, min_fibers e max_fibers dizionari fibra: percentuale; includi solo vincoli espliciti, non preferenze)."},
            {"role": "user", "content": [
                {"type": "text", "text": preferences},
                {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + encoded}}
            ]}
        ]})
    if response.status_code != 200:
        raise ValueError(f"Errore server locale: {response.status_code}")
    return parse_analysis(response.json()["choices"][0]["message"]["content"])
