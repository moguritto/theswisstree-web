#!/usr/bin/env python3
"""Pruebas básicas de la web estática publicada en docs/.

Uso (desde la raíz del repositorio):
    python3 scripts/pruebas/comprobar_web.py

Solo usa la biblioteca estándar de Python 3. Devuelve código 1 si hay errores.
Comprueba:
  - que cada HTML se puede analizar y tiene <html lang="es…"> y <title>;
  - que los enlaces, imágenes, scripts y hojas de estilo internos existen;
  - que las anclas internas (#id), también las de otra página, apuntan a un id existente;
  - que los enlaces con target="_blank" llevan rel="noopener";
  - que no quedan console.log ni enlaces de spam conocidos en los HTML;
  - (aviso) imágenes que se cargan de theswisstree.ch en lugar de docs/;
  - que sitemap.xml es XML válido y sus URL existen en docs/;
  - que robots.txt y CNAME existen;
  - SEO técnico de las páginas indexables: <title> y meta description únicos (50-160
    caracteres), canonical absoluto y coherente con la ruta, og:url = canonical, Open Graph
    y Twitter completos con imagen absoluta que existe en docs/, JSON-LD válido y sin URL
    relativas, sin meta generator; el sitemap lista exactamente esas páginas y robots.txt
    lo anuncia; las redirecciones llevan noindex y apuntan a una página que existe;
  - que scripts/calcada/cfg_swiss.py ya no cambiaría nada de docs/ (las correcciones
    hechas a mano están también en la configuración y sobreviven a una regeneración).
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs")
RAIZ = os.path.normpath(RAIZ)
DOMINIO = "theswisstree.com"
# dominios de spam que se inyectaron en el WordPress hackeado
SPAM = re.compile(r"yaseo\.app|casino|viagra|betting", re.I)

errores, avisos = [], []
_ids_cache = {}


def ids_de(ruta):
    """ids y names de una página local (con caché)."""
    if ruta not in _ids_cache:
        a = Analizador()
        a.feed(open(ruta, encoding="utf-8").read())
        _ids_cache[ruta] = a.ids
    return _ids_cache[ruta]


class Analizador(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.titulo = False
        self.ids = set()
        self.refs = []      # (etiqueta, atributo, valor)
        self.blank_sin_noopener = []
        self.en_svg = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title" and not self.en_svg:
            self.titulo = True
        if tag == "svg":
            self.en_svg += 1
        for k in ("id", "name"):
            if a.get(k):
                self.ids.add(a[k])
        for attr in ("href", "src", "poster", "data-src"):
            if a.get(attr):
                self.refs.append((tag, attr, a[attr]))
        for attr in ("srcset", "data-srcset"):
            for parte in (a.get(attr) or "").split(","):
                if parte.strip():
                    self.refs.append((tag, attr, parte.strip().split()[0]))
        if tag == "a" and a.get("target") == "_blank":
            rel = (a.get("rel") or "").split()
            if "noopener" not in rel and "noreferrer" not in rel:
                self.blank_sin_noopener.append(a.get("href"))

    def handle_endtag(self, tag):
        if tag == "svg" and self.en_svg:
            self.en_svg -= 1


def destino_local(origen, url):
    """Ruta en disco de una URL interna, o None si es externa."""
    p = urlsplit(url)
    if p.scheme in ("http", "https"):
        if p.netloc not in (DOMINIO, "www." + DOMINIO):
            return None
        ruta = p.path
        base = RAIZ
        ruta = ruta.lstrip("/")
    elif p.scheme or url.startswith("//"):
        return None
    else:
        ruta = p.path
        if not ruta:
            return None
        if ruta.startswith("/"):
            base, ruta = RAIZ, ruta.lstrip("/")
        else:
            base = os.path.dirname(origen)
    destino = os.path.normpath(os.path.join(base, unquote(ruta)))
    if os.path.isdir(destino) or url.split("?")[0].split("#")[0].endswith("/"):
        destino = os.path.join(destino, "index.html")
    return destino


def comprobar_html(ruta):
    rel = os.path.relpath(ruta, RAIZ)
    texto = open(ruta, encoding="utf-8").read()
    a = Analizador()
    try:
        a.feed(texto)
        a.close()
    except Exception as e:  # noqa: BLE001
        errores.append(f"{rel}: no se puede analizar el HTML ({e})")
        return
    if not a.lang or not a.lang.lower().startswith("es"):
        errores.append(f"{rel}: lang='{a.lang}' (la web está en castellano, debería ser es-ES)")
    if not a.titulo:
        errores.append(f"{rel}: falta <title>")
    for href in a.blank_sin_noopener:
        errores.append(f"{rel}: target=\"_blank\" sin rel=\"noopener\" -> {href}")
    for m in SPAM.finditer(texto):
        errores.append(f"{rel}: posible enlace de spam -> {texto[max(0, m.start() - 40):m.end() + 20]!r}")
    if "console.log(" in re.sub(r"<script[^>]*src=[^>]*>", "", texto):
        avisos.append(f"{rel}: contiene console.log en el HTML")
    for tag, attr, url in a.refs:
        if url.startswith(("mailto:", "tel:", "javascript:", "data:", "whatsapp:")):
            continue
        if url.startswith("#"):
            frag = unquote(url[1:])
            if frag and frag not in a.ids and not frag.startswith("elementor-action"):
                errores.append(f"{rel}: ancla #{frag} sin destino ({tag} {attr})")
            continue
        if tag == "img" and attr in ("src", "data-src") and url.startswith("http") and "theswisstree.ch" in url:
            avisos.append(f"{rel}: imagen alojada en otro dominio (si deja de responder saldrá en blanco) -> {url}")
        destino = destino_local(ruta, url)
        if destino and not os.path.exists(destino):
            errores.append(f"{rel}: {tag}[{attr}] apunta a un archivo que no existe -> {url}")
        elif destino and "#" in url and destino.endswith(".html"):
            frag = unquote(url.split("#", 1)[1])
            if frag and frag not in ids_de(destino):
                errores.append(f"{rel}: ancla {url} sin destino en {os.path.relpath(destino, RAIZ)}")


def meta(texto, clave):
    m = re.search(r'<meta (?:name|property)="' + re.escape(clave) + r'" content="([^"]*)"', texto)
    return m.group(1) if m else None


def comprobar_seo(htmls):
    indexables, titulos, descripciones = {}, {}, {}
    for ruta in htmls:
        rel = os.path.relpath(ruta, RAIZ)
        texto = open(ruta, encoding="utf-8").read()
        esperado = "https://" + DOMINIO + "/" + (os.path.dirname(rel) + "/" if os.path.dirname(rel) else "")
        canonical = re.search(r'<link rel="canonical" href="([^"]*)"', texto)
        robots = meta(texto, "robots") or ""
        if "noindex" in robots:
            destino = re.search(r'http-equiv="refresh" content="0; url=([^"]*)"', texto)
            if destino and not os.path.exists(destino_local(ruta, destino.group(1)) or ""):
                errores.append(f"{rel}: la redirección apunta a una página que no existe ({destino.group(1)})")
            continue
        indexables[esperado] = rel
        titulo = re.search(r"<title>([^<]*)</title>", texto)
        titulo = titulo.group(1).strip() if titulo else ""
        titulos.setdefault(titulo, []).append(rel)
        desc = meta(texto, "description") or ""
        descripciones.setdefault(desc, []).append(rel)
        if not 50 <= len(desc) <= 160:
            errores.append(f"{rel}: meta description de {len(desc)} caracteres (debe tener 50-160)")
        if not canonical or canonical.group(1) != esperado:
            errores.append(f"{rel}: canonical {canonical.group(1) if canonical else None} (esperado {esperado})")
        if meta(texto, "og:url") != esperado:
            errores.append(f"{rel}: og:url {meta(texto, 'og:url')} (esperado {esperado})")
        for clave in ("og:title", "og:description", "og:image", "og:type", "og:locale", "twitter:card"):
            if not meta(texto, clave):
                errores.append(f"{rel}: falta {clave}")
        if meta(texto, "og:locale") not in (None, "es_ES"):
            errores.append(f"{rel}: og:locale={meta(texto, 'og:locale')}")
        for clave in ("og:image", "og:image:secure_url", "twitter:image"):
            img = meta(texto, clave)
            if img is None:
                continue
            if not img.startswith("https://" + DOMINIO + "/"):
                errores.append(f"{rel}: {clave} debe ser una URL absoluta de {DOMINIO} -> {img}")
            elif not os.path.exists(destino_local(ruta, img)):
                errores.append(f"{rel}: {clave} apunta a una imagen que no existe en docs/ -> {img}")
        if meta(texto, "generator"):
            errores.append(f"{rel}: meta generator ({meta(texto, 'generator')})")
        for bloque in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', texto, re.S):
            try:
                datos = json.loads(bloque)
            except ValueError as e:
                errores.append(f"{rel}: JSON-LD no válido ({e})")
                continue
            for valor in re.findall(r'"(?:@id|url|target)": "([^"]*)"', json.dumps(datos, ensure_ascii=False)):
                if not valor.startswith("http"):
                    errores.append(f"{rel}: JSON-LD con URL relativa o vacía -> {valor!r}")
            if '"en-US"' in json.dumps(datos):
                errores.append(f"{rel}: JSON-LD con inLanguage en-US")
    for t, paginas in titulos.items():
        if not t or len(paginas) > 1:
            errores.append(f"<title> vacío o repetido en {paginas}")
    for d, paginas in descripciones.items():
        if d and len(paginas) > 1:
            errores.append(f"meta description repetida en {paginas}")
    # sitemap y robots coherentes con las páginas indexables
    try:
        arbol = ET.parse(os.path.join(RAIZ, "sitemap.xml"))
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = {l.text.strip() for l in arbol.findall(".//s:loc", ns)}
        if locs != set(indexables):
            errores.append(f"sitemap.xml no coincide con las páginas indexables: sobran {sorted(locs - set(indexables))}, "
                           f"faltan {sorted(set(indexables) - locs)}")
    except Exception:  # noqa: BLE001  (el XML ya se valida en comprobar_sitemap)
        pass
    robots_txt = open(os.path.join(RAIZ, "robots.txt"), encoding="utf-8").read() if os.path.exists(
        os.path.join(RAIZ, "robots.txt")) else ""
    if f"Sitemap: https://{DOMINIO}/sitemap.xml" not in robots_txt:
        errores.append("robots.txt no anuncia el sitemap")
    if re.search(r"^Disallow:\s*/\s*$", robots_txt, re.M):
        errores.append("robots.txt bloquea toda la web")


def comprobar_cfg(htmls):
    """La configuración de la copia calcada no debe cambiar nada de lo ya publicado."""
    cfg = os.path.join(RAIZ, "..", "scripts", "calcada", "cfg_swiss.py")
    if not os.path.exists(cfg):
        return
    entorno = {}
    exec(open(cfg, encoding="utf-8").read(), entorno)
    for ruta in htmls:
        texto = open(ruta, encoding="utf-8").read()
        if "Redirigiendo" in texto:
            continue
        nuevo = texto
        for patron, sustituto in entorno.get("SUBS", []):
            nuevo = re.sub(patron, sustituto, nuevo, flags=re.S)
        if nuevo != texto:
            errores.append(f"{os.path.relpath(ruta, RAIZ)}: cfg_swiss.py todavía lo cambiaría "
                           "(falta aplicar a docs/ alguna corrección de la configuración)")


def comprobar_sitemap():
    ruta = os.path.join(RAIZ, "sitemap.xml")
    try:
        arbol = ET.parse(ruta)
    except Exception as e:  # noqa: BLE001
        errores.append(f"sitemap.xml no es XML válido ({e})")
        return
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    for loc in arbol.findall(".//s:loc", ns):
        destino = destino_local(os.path.join(RAIZ, "index.html"), loc.text.strip())
        if destino and not os.path.exists(destino):
            errores.append(f"sitemap.xml: {loc.text} no existe en docs/")


def main():
    htmls = []
    for carpeta, _, archivos in os.walk(RAIZ):
        if "wp-content" in carpeta or "wp-includes" in carpeta:
            continue
        htmls += [os.path.join(carpeta, f) for f in archivos if f.endswith(".html")]
    for h in sorted(htmls):
        comprobar_html(h)
    comprobar_sitemap()
    comprobar_seo(sorted(htmls))
    comprobar_cfg(sorted(htmls))
    # tipografías servidas desde la propia web: sin peticiones a Google y con todos los woff2
    css_fuentes = os.path.join(RAIZ, "wp-content", "fuentes", "fuentes.css")
    if os.path.exists(css_fuentes):
        for h in htmls:
            if "fonts.googleapis.com" in open(h, encoding="utf-8").read():
                errores.append(f"{os.path.relpath(h, RAIZ)}: sigue cargando fonts.googleapis.com")
        for url in re.findall(r"url\(([^)]+)\)", open(css_fuentes, encoding="utf-8").read()):
            if not os.path.exists(os.path.join(os.path.dirname(css_fuentes), url.strip("'\""))):
                errores.append(f"wp-content/fuentes/fuentes.css: falta {url}")
    for f in ("robots.txt", "CNAME", ".nojekyll"):
        if not os.path.exists(os.path.join(RAIZ, f)):
            errores.append(f"falta docs/{f}")
    for a in dict.fromkeys(avisos):
        print("AVISO:", a)
    for e in errores:
        print("ERROR:", e)
    print(f"\n{len(htmls)} páginas revisadas: {len(errores)} errores, {len(dict.fromkeys(avisos))} avisos.")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
