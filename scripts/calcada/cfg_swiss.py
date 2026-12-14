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
]
SUBS += [(re.escape(a), b.replace('\\', r'\\')) for a, b in ORTOGRAFIA]

# Texto alternativo para logotipos que venían con alt="" (accesibilidad)
ALT_LOGOS = {
    '350x350-logo-': 'The Swiss Tree',
    'cropped-logo_the_swiss-tree_350px-': 'The Swiss Tree',
    'google-reviews.png': 'Opiniones en Google',
    'unicef-logo.png': 'UNICEF',
    'grenpeace-logo-7.png': 'Greenpeace',
    'Arzte-ohne-Grenzen-1.png': 'Médicos Sin Fronteras',
    'peta.png': 'PETA',
    'unhcr-logo-Switzerland-de.png': 'ACNUR',
}


def _alt_logo(m):
    t = m.group(0)
    for clave, texto in ALT_LOGOS.items():
        if clave in t:
            return t.replace('alt=""', f'alt="{texto}"', 1)
    return t


SUBS.append((r'<img\b[^>]*alt=""[^>]*>', _alt_logo))
