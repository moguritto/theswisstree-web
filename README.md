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

```bash
python3 scripts/pruebas/comprobar_web.py
```

No necesita dependencias. Revisa todas las páginas de `docs/` (sin entrar en `wp-content/` ni `wp-includes/`) y comprueba:

- que el HTML se puede analizar, tiene `<title>` y `lang="es…"`;
- que los enlaces, imágenes (`src`, `srcset`, `data-src`), scripts y hojas de estilo internos existen;
- que las anclas `#id` (también las de otra página, como `../#company`) apuntan a un elemento existente;
- que los enlaces con `target="_blank"` llevan `rel="noopener"`;
- que no quedan `console.log` ni enlaces de spam conocidos;
- que `sitemap.xml` es válido y sus URL existen, y que están `robots.txt`, `CNAME` y `.nojekyll`.

Termina con código 0 si todo está bien y 1 si hay algún error.

## Despliegue

Se publica con **GitHub Pages** desde la carpeta `docs/` (la rama de origen se configura en Ajustes → Pages; lo habitual es `main`, pero no se puede comprobar desde el repositorio). El dominio está en `docs/CNAME` (`theswisstree.com`) y `docs/.nojekyll` evita que GitHub procese la web con Jekyll. Cualquier cambio que llegue a esa rama se publica solo.

## Volver a generar la copia

`scripts/calcada/build.py` es el script común de las copias calcadas (lo comparte con otras webs; por eso su ayuda habla de espacioteots.org). Necesita el ZIP descomprimido que exporta Simply Static, que **no** está en el repositorio:

```bash
python3 scripts/calcada/build.py RUTA_DEL_ZIP_DESCOMPRIMIDO docs scripts/calcada/extra.txt scripts/calcada/cfg_swiss.py
```

`scripts/calcada/cfg_swiss.py` es la configuración de esta web: páginas que se copian, redirecciones, sustituciones (spam, enlaces, ortografía, textos alternativos) y los botones de WhatsApp y correo que sustituyen al formulario. Las correcciones hechas a mano en `docs/` están también en ese archivo, para que no se pierdan si se regenera.

## Estructura

```
docs/                      web publicada
  index.html               portada
  aviso-legal-y-privacidad/
  politica-de-cookies/
  <otras carpetas>/        redirecciones de direcciones antiguas
  wp-content/              imágenes, vídeos, CSS y JS de Elementor y plugins
  wp-includes/             jQuery y scripts de WordPress
  CNAME, .nojekyll, robots.txt, sitemap.xml
scripts/
  calcada/                 generador de la copia estática y configuración
  pruebas/                 pruebas básicas (comprobar_web.py)
```
