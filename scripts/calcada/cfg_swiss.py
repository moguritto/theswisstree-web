# The Swiss Tree: copia calcada de la portada y textos legales; sin el spam inyectado en el WordPress
import re
DOMAIN = "theswisstree.com"
PAGES = {"": "", "aviso-legal-y-privacidad/": "aviso-legal-y-privacidad/", "politica-de-cookies/": "politica-de-cookies/"}
REDIRECTS = {p: "" for p in ["the-swiss-tree/", "home-hina/", "home2/", "dental-clinic/", "home/", "sample-page/", "hello-world/",
                              "terms-and-conditions/", "legal-notice/", "privacy-policy/", "category/", "author/"]}
REDIRECTS["legal-notice/"] = "aviso-legal-y-privacidad/"
REDIRECTS["privacy-policy/"] = "aviso-legal-y-privacidad/"
REDIRECTS["terms-and-conditions/"] = "aviso-legal-y-privacidad/"
EXTERNAL = {}
INSTAGRAM = "https://www.instagram.com/theswisstree/"
INSTAGRAM_TXT = "Ver The Swiss Tree en Instagram"
EVENTON_STATIC = None
WA = "https://wa.me/34644632663"
BOTONES = ('<div class="elementor-widget-container" style="text-align:center;display:flex;gap:12px;justify-content:center;flex-wrap:wrap;padding:12px 0">'
           f'<a class="elementor-button elementor-button-link elementor-size-sm" href="{WA}" target="_blank" rel="noopener">'
           '<span class="elementor-button-content-wrapper"><span class="elementor-button-text">ESCRÍBENOS POR WHATSAPP</span></span></a>'
           '<a class="elementor-button elementor-button-link elementor-size-sm" href="mailto:info@theswisstree.com?subject=Proyecto">'
           '<span class="elementor-button-content-wrapper"><span class="elementor-button-text">ESCRÍBENOS POR CORREO</span></span></a></div>')
WIDGETS = {"elementor-widget-form": BOTONES}
SUBS = [
    # bloque oculto de enlaces basura (inyectado en el WordPress hackeado)
    (r'<div style="overflow: hidden; height: 1px;">.*?</div>', ''),
    # enlace de spam SEO inyectado al final del <body>
    (r'\n?<a href="https?://yaseo\.app/?">Found</a>\.?', ''),
    # enlaces a clientes pasados por el redirector externo nullrefer.com (HTTP) -> enlace directo
    (r'href="http://nullrefer\.com/\?([^"]*)"( target="_blank")? rel="noopener"', r'href="\1"\2 rel="noopener noreferrer"'),
    (r'href="http://nullrefer\.com/\?([^"]*)"', r'href="\1"'),
    (r'href="http://(tools\.google\.com|www\.apple\.com)/', r'href="https://\1/'),
    (r'href="tel:=\+?34(\d{9})"', r'href="tel:+34\1"'),
]
EXTRA_PAGES = []
LIVE_JSON = None

# Correcciones ortográficas y de castellano de España (solo textos propios, no testimonios)
ORTOGRAFIA = [
    ('elementor-item-anchor">Quienes somos</a>', 'elementor-item-anchor">Quiénes somos</a>'),
    ('Nuestro secreto es éste.', 'Nuestro secreto es este.'),
    ('elementor-size-default">Se visto como la', 'elementor-size-default">Sé visto como la'),
    ('clientes potenciales en sólo 6 semanas', 'clientes potenciales en solo 6 semanas'),
    ('pasión. Sólo estamos satisfechos', 'pasión. Solo estamos satisfechos'),
    ('posibles respuestas antes un diseño', 'posibles respuestas ante un diseño'),
    ('<strong>Declaracion de privacidad</strong>', '<strong>Declaración de privacidad</strong>'),
    ('no dañan su computadora', 'no dañan su ordenador'),
    ('se almacenan en su computadora', 'se almacenan en su ordenador'),
    ('Nombre de host de la computadora que accede', 'Nombre de host del ordenador que accede'),
    ('almacenados en su computadora', 'almacenados en su ordenador'),
    ('a Google Analitys,', 'a Google Analytics,'),
    ('estadísticas sobre las visitantes que', 'estadísticas sobre los visitantes que'),
    # la versión móvil de la sección de resultados tenía el titular en inglés
    ('elementor-size-default">WEBSITE DESIGN + DIGITAL CONVERSION = ROI RESULTS</h2>',
     'elementor-size-default">DISEÑO WEB + CONVERSIÓN DIGITAL = RESULTADOS ROI</h2>'),
    ('elementor-size-default">WEBSITE DESIGN + <br>DIGITAL CONVERSION <br>= ROI RESULTS</h2>',
     'elementor-size-default">DISEÑO WEB + <br>CONVERSIÓN DIGITAL <br>= RESULTADOS ROI</h2>'),
]
SUBS += [(re.escape(a), b.replace('\\', r'\\')) for a, b in ORTOGRAFIA]

# PROPUESTA: trato unificado de tú en los textos propios de la portada, los botones,
# el pie y el chat. Los textos legales siguen de usted (lo habitual) y los testimonios no se tocan.
TRATO = [
    ('Haga crecer su proyecto', 'Haz crecer tu proyecto'),
    ('alineada con sus objetivos', 'alineada con tus objetivos'),
    ('mejor para su marca única. Póngase en contacto con nosotros', 'mejor para tu marca única. Ponte en contacto con nosotros'),
    ('presencia social de su marca. Le proporcionamos soluciones sociales que impulsan su negocio, para que usted pueda centrarse en ocuparse de él.', 'presencia social de tu marca. Te proporcionamos soluciones sociales que impulsan tu negocio, para que puedas centrarte en ocuparte de él.'),
    ('Guiaremos a su equipo', 'Guiaremos a tu equipo'),
    ('dirigir el tráfico a su sitio web', 'dirigir el tráfico a tu sitio web'),
    ('que hacen sonar su teléfono.', 'que hacen sonar tu teléfono.'),
    ('su sitio web es su herramienta de ventas', 'tu sitio web es tu herramienta de ventas'),
    ('en la intersección de sus sueños y la realidad', 'en la intersección de tus sueños y la realidad'),
    ('encantados de ofrecerle una orientación sincera', 'encantados de ofrecerte una orientación sincera'),
    ('la confianza en su marca. The Swiss Tree', 'la confianza en tu marca. The Swiss Tree'),
]
SUBS += [(re.escape(a), b.replace('\\', r'\\')) for a, b in TRATO]

# Texto alternativo para los logotipos propios que venían con alt="" (accesibilidad).
# Los logotipos que se cargan desde theswisstree.ch se dejan con alt="": si ese dominio no
# responde, un alt con texto haría aparecer ese texto en la portada.
ALT_LOGOS = {
    '350x350-logo-': 'The Swiss Tree',
    'cropped-logo_the_swiss-tree_350px-': 'The Swiss Tree',
}


def _alt_logo(m):
    t = m.group(0)
    for clave, texto in ALT_LOGOS.items():
        if clave in t:
            return t.replace('alt=""', f'alt="{texto}"', 1)
    return t


SUBS.append((r'<img\b[^>]*alt=""[^>]*>', _alt_logo))


# Accesibilidad del portafolio y del equipo (jet-team-member):
# - los enlaces con solo icono reciben aria-label con el nombre del cliente;
# - los enlaces vacíos (href="#") se ocultan a lectores de pantalla y al tabulador;
# - los alt que eran un nombre de archivo pasan a alt="" (el nombre ya está en texto).
def _a11y_miembro(m):
    b = m.group(0)
    nom = re.search(r'<h3 class="jet-team-member__name">(.*?)</h3>', b, re.S)
    nombre = ' '.join(re.sub(r'<[^>]+>', ' ', nom.group(1)).split()) if nom else ''

    def enlace(a):
        t, href = a.group(0), a.group(1)
        if 'aria-label' in t or href == '#':
            return t
        tipo = 'Facebook' if 'facebook.com' in href else 'Instagram' if 'instagram.com' in href else 'sitio web'
        etiqueta = f'{nombre}: {tipo}' if nombre else tipo
        return t[:-1] + f' aria-label="{etiqueta} (se abre en una pestaña nueva)">'
    return re.sub(r'<a href="([^"]*)"[^>]*>(?=<div class="jet-team-member__socials-icon")', enlace, b)


SUBS += [
    (r'<div class="jet-team-member [^"]*">.*?</figure>', _a11y_miembro),
    (r'<div class="jet-team-member__socials-item"><a href="#"></a>',
     '<div class="jet-team-member__socials-item"><a href="#" aria-hidden="true" tabindex="-1"></a>'),
    (r'alt="[^"]*\.(?:jpg|jpeg|png|webp)"', 'alt=""'),
    (r'aria-label="Menu Toggle"', 'aria-label="Abrir o cerrar el menú"'),
    (r'<span class="elementor-screen-only">Menu</span>', '<span class="elementor-screen-only">Menú</span>'),
    (r'class="joinchat__close" aria-label="Close"', 'class="joinchat__close" aria-label="Cerrar"'),
]


# ---------------------------------------------------------------------------
# Idioma, enlaces externos y SEO técnico.
# Ojo: build.py aplica SUBS ANTES de reescribir las rutas (/wp-content -> ./wp-content),
# así que estas reglas aceptan las dos formas.
# ---------------------------------------------------------------------------
import json as _json

URL_BASE = f"https://{DOMAIN}/"
TITULO_PORTADA = "Diseño web y marketing digital | The Swiss Tree"
DESCRIPCIONES = {
    "": "Diseño web, desarrollo a medida, redes sociales y SEO para impulsar las ventas y la "
        "confianza en tu marca. The Swiss Tree, en A Coruña y Lugo.",
    "aviso-legal-y-privacidad/": "Aviso legal y política de privacidad de El árbol suizo (The Swiss Tree): "
        "datos del titular, condiciones de uso del sitio y tratamiento de datos personales.",
    "politica-de-cookies/": "Política de cookies de El árbol suizo (The Swiss Tree): qué son las cookies, "
        "cuáles se usan en esta web y cómo aceptarlas, rechazarlas o configurarlas.",
}
# descripción original de cada página -> página (para sustituirla en meta, og y twitter)
_DESC_ORIGINAL = {
    "-25% de descuento para renovar su sitio web, sólo hasta el 31 de octubre.": "",
    "El presente Aviso Legal regula el acceso, navegación y uso del presente sitio,a través de la siguiente "
    "dirección de correo electrónico info@elarbolsuizo.com.": "aviso-legal-y-privacidad/",
    "¿Qué son las cookies? Una “Cookie” es un pequeño archivo que se almacena en el ordenador del usuario, "
    "tablet, smartphone o cualquier otro dispositivo con...": "politica-de-cookies/",
}


def _noopener(m):
    t = m.group(0)
    if re.search(r'href="#', t):                      # ancla de la misma página: sin pestaña nueva
        return t.replace(' target="_blank"', '')
    if re.search(r'\brel=', t):
        return t
    return t.replace('target="_blank"', 'target="_blank" rel="noopener"')


def _jsonld(m):
    """Sustituye el JSON-LD de Rank Math (URL relativas o vacías, en-US, buscador y autor de WordPress)."""
    try:
        datos = _json.loads(m.group(1))
    except ValueError:
        return m.group(0)
    nodos = datos.get("@graph", [datos])
    if any(str(n.get("@id", "")).startswith(URL_BASE) for n in nodos):
        return m.group(0)                                  # ya está limpio
    art = next((n for n in nodos if "#richSnippet" in str(n.get("@id", ""))), {})
    ruta = str(art.get("@id", "#")).split("#")[0].strip("/")
    ruta = ruta + "/" if ruta else ""
    url = URL_BASE + ruta
    org = {"@id": URL_BASE + "#organization"}
    web = {"@id": URL_BASE + "#website"}
    pagina = {
        "@type": "WebPage", "@id": url + "#webpage", "url": url,
        "name": art.get("name") or art.get("headline") or TITULO_PORTADA,
        "description": DESCRIPCIONES.get(ruta, art.get("description", "")),
        "isPartOf": web, "inLanguage": "es-ES",
    }
    for k in ("datePublished", "dateModified"):
        if art.get(k):
            pagina[k] = art[k]
    grafo = []
    if ruta == "":
        grafo.append({
            "@type": "Organization", **org, "name": "The Swiss Tree", "url": URL_BASE,
            "logo": {"@type": "ImageObject",
                     "url": URL_BASE + "wp-content/uploads/2021/02/cropped-logo_the_swiss-tree_350px-2.jpg",
                     "width": 300, "height": 300},
            "sameAs": ["https://www.instagram.com/theswisstree/", "https://www.facebook.com/theswisstree"],
        })
        grafo.append({"@type": "WebSite", **web, "url": URL_BASE, "name": "The Swiss Tree",
                      "publisher": org, "inLanguage": "es-ES"})
        pagina["about"] = org
    grafo.append(pagina)
    nuevo = _json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False)
    return f'<script type="application/ld+json" class="rank-math-schema">{nuevo}</script>'


def _descripcion(m):
    pagina = _DESC_ORIGINAL.get(m.group(2))
    return m.group(1) + (DESCRIPCIONES[pagina] if pagina is not None else m.group(2)) + '"'


SUBS += [
    (r'<html lang="en-US"', '<html lang="es-ES"'),
    (r'(<meta property="og:locale" content=")en_US"', r'\1es_ES"'),
    (r'<a\b[^>]*target="_blank"[^>]*>', _noopener),
    # metadatos: generador de WordPress fuera, títulos y nombre del sitio en castellano
    (r'<meta name="generator" content="WordPress[^"]*"\s*/?>\n?', ''),
    (r'(<meta (?:property|name)="(?:og|twitter):title" content=")Web Design and Digital Marketing \| The Swiss Tree"',
     r'\1' + TITULO_PORTADA + '"'),
    (r'(<meta property="og:site_name" content=")[^"]*"', r'\1The Swiss Tree"'),
    (r'(<meta property="og:image:alt" content=")The Swiss Tree ES"', r'\1The Swiss Tree"'),
    # Open Graph y Twitter necesitan URL absolutas en las imágenes
    (r'(<meta (?:property|name)="(?:og:image|og:image:secure_url|twitter:image)" content=")'
     r'(?:https?://(?:www\.)?' + re.escape(DOMAIN) + r')?(?:\.{1,2}/)*/?(wp-content/[^"]+)"',
     r'\1' + URL_BASE + r'\2"'),
    (r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")([^"]*)"',
     _descripcion),
    (r'<script type="application/ld\+json" class="rank-math-schema">(.*?)</script>', _jsonld),
]


# Enlaces a copias de Google Translate (translate.googleusercontent.com) -> página original en castellano
def _sin_translate(m):
    from urllib.parse import unquote
    destino = re.search(r'&(?:amp;)?u=([^&"]*)', m.group(0))
    if not destino:
        return m.group(0)
    url = unquote(destino.group(1)).replace("hl=en", "hl=es").replace("http://tools.google.com/", "https://tools.google.com/")
    return f'href="{url}"'


SUBS.append((r'href="https://translate\.googleusercontent\.com/translate_c\?[^"]*"', _sin_translate))


# Rendimiento sin cambio visual (auditoría Lighthouse):
# - los logotipos de tecnologías se ven a 67-108 px, pero su atributo sizes pedía hasta 800 px;
#   con un sizes ajustado el navegador elige la variante pequeña del srcset (misma imagen);
#   lo mismo con el logotipo de la cabecera de móvil (se ve a 55 px y pedía 300 px);
# - Google Fonts con display=swap: el texto se ve mientras carga la fuente;
# - el botón de cerrar del chat de WhatsApp es un <div> con aria-label: necesita role="button".
LOGOS_TECNOLOGIAS = ("html5_tst", "css_tst", "ajax-x1", "java_css2", "jquery.png", "jquery-300x254",
                     "nextpng.com_", "google-analytics-")


def _sizes_logos(m):
    t = m.group(0)
    if any(n in t for n in LOGOS_TECNOLOGIAS) and "srcset" in t:
        t = re.sub(r'(\s(?:data-)?sizes=")[^"]*"', r'\g<1>(max-width: 767px) 70px, 110px"', t)
    elif "350x350-logo-" in t and "srcset" in t:   # logotipo de la cabecera de móvil (se ve a 55 px)
        t = re.sub(r'(\s(?:data-)?sizes=")[^"]*"', r'\g<1>(max-width: 767px) 60px, 300px"', t)
    return t


SUBS += [
    (r'<img\b[^>]*>', _sizes_logos),
    (r'(fonts\.googleapis\.com/css\?[^"\']*?)display=auto', r'\1display=swap'),
    (r'<div class="joinchat__close" aria-label="Cerrar">', '<div class="joinchat__close" role="button" aria-label="Cerrar">'),
]


# Enlaces de los textos legales
SUBS += [
    # el enlace a la ayuda de Chrome tenía el parámetro vacío y el texto con comillas «»
    (r'href="https://support\.google\.com/chrome/answer/95647\?hl="([^>]*)>support\.google\.com/chrome/answer/95647\?hl=»es»</a>',
     r'href="https://support.google.com/chrome/answer/95647?hl=es"\1>support.google.com/chrome/answer/95647?hl=es</a>'),
    # el texto visible de dos enlaces decía hl=en aunque el enlace ya va a la versión en castellano
    (r'>https://support\.google\.com/analytics/answer/6004245\?hl=en</a>', '>https://support.google.com/analytics/answer/6004245?hl=es</a>'),
    (r'>http://tools\.google\.com/dlpage/gaoptout\?hl=en</a>', '>https://tools.google.com/dlpage/gaoptout?hl=es</a>'),
    # «Más información en: Política de Cookies» llevaba a la política de otro dominio: ahora a la propia
    (r'href="https?://(?:www\.)?elarbolsuizo\.com/politica-de-cookies/?"(?: target="_blank")?(?: rel="noopener")?',
     'href="/politica-de-cookies/"'),
]

# Ajustes de CSS sin cambio visual:
# - solo en móvil: los enlaces largos y las tablas de los textos legales desbordaban la pantalla
#   a 360 px y obligaban a desplazar la página en horizontal;
# - el menú desplegable cerrado (aria-hidden="true") seguía recibiendo el foco del tabulador:
#   se oculta con visibility, con retraso al cerrar para conservar la animación de Elementor.
ESTILO_MOVIL = ('<style id="ajustes-copia-estatica">@media (max-width:767px){'
                '.elementor-widget-text-editor a{overflow-wrap:anywhere;word-break:break-word}'
                '.elementor-widget-text-editor table{display:block;max-width:100%;overflow-x:auto}}'
                '.elementor-nav-menu--dropdown.elementor-nav-menu__container[aria-hidden="true"]'
                '{visibility:hidden;transition:max-height .3s,transform .3s,visibility 0s linear .3s}'
                '.elementor-nav-menu--dropdown.elementor-nav-menu__container[aria-hidden="false"]'
                '{visibility:visible;transition:max-height .3s,transform .3s,visibility 0s}</style>')
SUBS.append((r'(?:<style id="ajustes-copia-estatica">.*?</style>\n)?</head>', ESTILO_MOVIL + '\n</head>'))
