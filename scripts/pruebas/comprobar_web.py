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
  - que sitemap.xml es XML válido y sus URL existen en docs/;
  - que robots.txt y CNAME existen.
"""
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
        destino = destino_local(ruta, url)
        if destino and not os.path.exists(destino):
            errores.append(f"{rel}: {tag}[{attr}] apunta a un archivo que no existe -> {url}")
        elif destino and "#" in url and destino.endswith(".html"):
            frag = unquote(url.split("#", 1)[1])
            if frag and frag not in ids_de(destino):
                errores.append(f"{rel}: ancla {url} sin destino en {os.path.relpath(destino, RAIZ)}")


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
    for f in ("robots.txt", "CNAME", ".nojekyll"):
        if not os.path.exists(os.path.join(RAIZ, f)):
            errores.append(f"falta docs/{f}")
    for a in avisos:
        print("AVISO:", a)
    for e in errores:
        print("ERROR:", e)
    print(f"\n{len(htmls)} páginas revisadas: {len(errores)} errores, {len(avisos)} avisos.")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
