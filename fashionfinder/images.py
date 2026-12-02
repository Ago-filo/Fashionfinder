"""Download product thumbnails only; reference photos stay local."""
import io
from urllib.parse import urljoin
import requests
from PIL import Image
from fashionfinder.pages import public_url, robots_allowed

def image_url(product):
    raw = product.get("image")
    if isinstance(raw,list):
        raw = raw[0] if raw else None
    if isinstance(raw,dict):
        raw = raw.get("contentUrl") or raw.get("url")
    return urljoin(product["source_url"],raw) if isinstance(raw,str) and raw else None

def download_image(url):
    public_url(url)
    with requests.Session() as session:
        session.trust_env = False
        if not robots_allowed(session,url):
            raise ValueError("Accesso immagine non consentito")
        with session.get(url,timeout=(5,12),stream=True,allow_redirects=False) as response:
            if response.status_code != 200 or not response.headers.get("Content-Type","").startswith("image/"):
                raise ValueError("Immagine non disponibile")
            data = bytearray()
            for chunk in response.iter_content(16384):
                data.extend(chunk)
                if len(data)>5_000_000:
                    raise ValueError("Immagine troppo grande")
    with Image.open(io.BytesIO(data)) as im:
        if im.width*im.height>20_000_000:
            raise ValueError("Risoluzione eccessiva")
        im.thumbnail((512,512))
        return im.convert("RGB")
