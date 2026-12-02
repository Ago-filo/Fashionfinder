"""Bounded product page retrieval. Reject nonpublic destinations and redirects."""
import ipaddress
import socket
from urllib.parse import urlsplit, urljoin
from urllib.robotparser import RobotFileParser
from concurrent.futures import ThreadPoolExecutor
import requests
from fashionfinder.extractors import extract_product
from fashionfinder.cache import ProductCache

def public_url(url):
    p = urlsplit(url)
    if p.scheme not in ("https","http") or not p.hostname or p.username or p.password:
        raise ValueError("URL non consentito")
    if p.port not in (None,80,443):
        raise ValueError("Porta non consentita")
    for item in socket.getaddrinfo(p.hostname,p.port or (443 if p.scheme=="https" else 80),type=socket.SOCK_STREAM):
        if not ipaddress.ip_address(item[4][0]).is_global:
            raise ValueError("Indirizzo non pubblico")
    return url

def robots_allowed(session, url):
    p = urlsplit(url)
    robots = f"{p.scheme}://{p.netloc}/robots.txt"
    public_url(robots)
    with session.get(robots,timeout=(5,10),stream=True,allow_redirects=False,
                     headers={"User-Agent":"Fashionfinder/0.4"}) as response:
        if response.status_code in (404,410):
            return True
        if response.status_code != 200:
            return False
        data = bytearray()
        for chunk in response.iter_content(8192):
            data.extend(chunk)
            if len(data)>500_000:
                return False
    parser = RobotFileParser()
    parser.parse(data.decode("utf-8",errors="replace").splitlines())
    return parser.can_fetch("Fashionfinder",url)

def fetch_product(url):
    with requests.Session() as session:
        session.trust_env = False
        for _ in range(4):
            public_url(url)
            if not robots_allowed(session,url):
                raise ValueError("Accesso non consentito o robots.txt non verificabile")
            with session.get(url,timeout=(5,12),stream=True,allow_redirects=False,
                             headers={"User-Agent":"Fashionfinder/0.4"}) as response:
                if response.is_redirect:
                    url = urljoin(url,response.headers["Location"])
                    continue
                response.raise_for_status()
                if "text/html" not in response.headers.get("Content-Type","").lower():
                    return None
                data = bytearray()
                for chunk in response.iter_content(16384):
                    data.extend(chunk)
                    if len(data)>2_000_000:
                        raise ValueError("Pagina troppo grande")
                product = extract_product(data.decode(response.encoding or "utf-8",errors="replace"))
                if product:
                    product["source_url"] = url
                return product
    raise ValueError("Troppi redirect")

def enrich(candidates, limit=20):
    cache = ProductCache()
    def one(candidate):
        try:
            url = candidate["url"]
            product = cache.get(url)
            if product is None:
                product = fetch_product(url)
                if product:
                    cache.put(url, product)
            return {**candidate,"product":product}
        except (requests.RequestException, OSError, ValueError) as exc:
            return {**candidate,"product":None,"error":str(exc)}
    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(one,candidates[:limit]))
