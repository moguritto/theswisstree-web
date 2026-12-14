# The Swiss Tree · copia estática

Copia calcada de [theswisstree.com](https://theswisstree.com) (antes un WordPress con Elementor), generada con Simply Static el 26/10/2026 y limpiada del spam que tenía inyectado el WordPress (bloque oculto de enlaces basura y un enlace a `yaseo.app` al final de cada página).

Es una web estática: solo HTML, CSS, JavaScript e imágenes. No hay servidor, base de datos ni formularios; el contacto se hace con botones a WhatsApp y al correo.

## Páginas

| Ruta | Contenido |
|---|---|
| `/` | Portada |
| `/aviso-legal-y-privacidad/` | Aviso legal y política de privacidad |
| `/politica-de-cookies/` | Política de cookies |

El resto de carpetas de `docs/` (`home/`, `legal-notice/`, `privacy-policy/`, etc.) son páginas de redirección para las direcciones antiguas del WordPress: llevan a la portada o al aviso legal y tienen `noindex`.

## Ver la web en local

Solo hace falta Python 3:

```bash
python3 -m http.server 8000 --bind 127.0.0.1 -d docs
```

y abrir <http://127.0.0.1:8000/>. Los enlaces son relativos, así que también funciona abriendo `docs/index.html` directamente en el navegador (salvo el vídeo de fondo en algunos navegadores).

## Pruebas

### Pruebas básicas (sin dependencias)

```bash
python3 scripts/pruebas/comprobar_web.py
```

Solo necesita Python 3. Revisa todas las páginas de `docs/` (sin entrar en `wp-content/` ni `wp-includes/`) y comprueba:

- que el HTML se puede analizar, tiene `<title>` y `lang="es…"`;
- que los enlaces, imágenes (`src`, `srcset`, `data-src`), scripts y hojas de estilo internos existen;
- que las anclas `#id` (también las de otra página, como `../#company`) apuntan a un elemento existente;
- que los enlaces con `target="_blank"` llevan `rel="noopener"`;
- que no quedan `console.log` ni enlaces de spam conocidos;
- que `sitemap.xml` es válido y sus URL existen, y que están `robots.txt`, `CNAME` y `.nojekyll`;
- **SEO técnico** de las páginas indexables: `<title>` y meta description únicos (50-160 caracteres), `canonical` y `og:url` coherentes con la ruta, Open Graph y Twitter completos con imagen absoluta que existe en `docs/`, JSON-LD válido sin URL relativas y sin meta `generator`; el sitemap lista exactamente esas páginas y `robots.txt` lo anuncia; las redirecciones llevan `noindex` y apuntan a una página que existe;
- que `scripts/calcada/cfg_swiss.py` ya no cambiaría nada de `docs/`, es decir, que todas las correcciones están también en la configuración y sobrevivirían a una regeneración.

Además da **avisos** (no errores) de las imágenes que se cargan de `theswisstree.ch` en vez de `docs/`.

Termina con código 0 si no hay errores y 1 si hay alguno.

### Prueba en navegador (opcional)

```bash
node scripts/pruebas/comprobar_navegador.js
```

Necesita Node.js y Playwright con Chromium (`npm i -g playwright && npx playwright install chromium`). Levanta su propio servidor en `127.0.0.1` y revisa las tres páginas a 360, 768 y 1280 px: que no haya desplazamiento horizontal, que no falle ningún recurso local y que no haya errores de JavaScript.

## Despliegue

Se publica con **GitHub Pages** desde la carpeta `docs/` (la rama de origen se configura en Ajustes → Pages; lo habitual es `main`, pero no se puede comprobar desde el repositorio). El dominio está en `docs/CNAME` (`theswisstree.com`) y `docs/.nojekyll` evita que GitHub procese la web con Jekyll. Cualquier cambio que llegue a esa rama se publica solo.

## Volver a generar la copia

`scripts/calcada/build.py` es el script común de las copias calcadas (lo comparte con otras webs; por eso su ayuda habla de espacioteots.org). Necesita el ZIP descomprimido que exporta Simply Static, que **no** está en el repositorio:

```bash
python3 scripts/calcada/build.py RUTA_DEL_ZIP_DESCOMPRIMIDO docs scripts/calcada/extra.txt scripts/calcada/cfg_swiss.py
```

`scripts/calcada/cfg_swiss.py` es la configuración de esta web: páginas que se copian, redirecciones, sustituciones (spam, enlaces, ortografía, textos alternativos) y los botones de WhatsApp y correo que sustituyen al formulario. Todas las correcciones de `docs/` están también en ese archivo, para que no se pierdan si se regenera (la prueba básica lo comprueba). Ojo: `build.py` aplica `SUBS` **antes** de reescribir las rutas (`/wp-content/…` → `./wp-content/…`), por eso las reglas aceptan las dos formas. `extra.txt` lista archivos que hay que copiar aunque el HTML no los enlace de forma relativa (las imágenes de Open Graph, que van con URL absoluta).

Las tipografías se sirven desde la propia web (`docs/wp-content/fuentes/`, con sus licencias OFL y Apache en `licencias/`). Como `build.py` borra `docs/` al regenerar, la copia de origen está en `scripts/calcada/fuentes/` y la opción `EXTRA_DIRS` de `cfg_swiss.py` la vuelve a copiar al final.

## Estructura

```
docs/                      web publicada
  index.html               portada
  aviso-legal-y-privacidad/
  politica-de-cookies/
  <otras carpetas>/        redirecciones de direcciones antiguas
  wp-content/              imágenes, vídeos, CSS y JS de Elementor y plugins
    fuentes/               tipografías servidas desde la propia web (woff2 + licencias)
  wp-includes/             jQuery y scripts de WordPress
  CNAME, .nojekyll, robots.txt, sitemap.xml
scripts/
  calcada/                 generador de la copia estática y configuración (fuentes/: origen de las tipografías)
  pruebas/                 comprobar_web.py (básica) y comprobar_navegador.js (Chromium)
```
