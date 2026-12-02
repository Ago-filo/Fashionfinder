"""Search candidates using a configured SearXNG instance."""
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import requests

def canonical(url):
    if not isinstance(url,str):
        return None
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname or p.username or p.password:
        return None
    query = [(k,v) for k,v in parse_qsl(p.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in ("gclid","fbclid")]
    return urlunsplit((p.scheme, p.netloc.lower(), p.path or "/", urlencode(query), ""))

def search(base, queries, limit=60):
    queries = list(dict.fromkeys(queries))[:20]
    def run(q):
        try:
            response = requests.get(base.rstrip("/") + "/search",
                params={"q": q, "format": "json"}, timeout=(5, 20))
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload,dict) or not isinstance(payload.get("results"),list):
                raise ValueError("Risposta SearXNG non valida")
            return payload["results"], None
        except (requests.RequestException, ValueError) as exc:
            return [], f"{q}: {exc}"
    candidates, errors, seen = [], [], set()
    with ThreadPoolExecutor(max_workers=3) as pool:
        for rows, error in pool.map(run, queries):
            if error:
                errors.append(error)
            for row in rows:
                if not isinstance(row,dict):
                    continue
                try:
                    url = canonical(row.get("url", ""))
                except ValueError:
                    continue
                if not url or url in seen or len(candidates) >= limit:
                    continue
                seen.add(url)
                candidates.append({"url":url,"title":row.get("title") or url,
                    "snippet":row.get("content") or ""})
    return candidates, errors
