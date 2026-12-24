# gaap72.github.io

Sitio de portafolio de **Genaro Aurelio Antonio Pacheco (Gaap72)**, desarrollador de Python y
TypeScript en Mérida, Yucatán, México. Se publica con GitHub Pages en
**https://gaap72.github.io/**.

<!-- CAPTURA: portada del sitio en escritorio, con el nombre, el rol y los proyectos destacados -->

## Qué es

Una sola página, en español con interruptor a inglés, que presenta los proyectos destacados,
cómo trabajo, las tecnologías que uso y cómo contactarme.

- **HTML, CSS y JavaScript sin dependencias**: sin frameworks, sin CDN, sin fuentes externas y
  sin rastreadores. Usa la tipografía del sistema.
- **Modo claro y oscuro** automático según el sistema (`prefers-color-scheme`).
- **Adaptable** desde 360 px hasta escritorio.
- **Accesible**: enlace «Saltar al contenido», foco visible, textos alternativos, encabezados en
  orden y animaciones que se desactivan con `prefers-reduced-motion`.
- **Bilingüe**: el botón del menú cambia todo el texto, el atributo `lang` y el título. Solo se
  guarda el idioma elegido en `localStorage`. El enlace `https://gaap72.github.io/?lang=en` abre
  el sitio directamente en inglés.
- **Para compartir**: `title` y `meta description` por idioma, Open Graph, Twitter Card,
  favicon SVG propio, `robots.txt`, `sitemap.xml` y una página `404.html` con el mismo diseño.

## Estructura

```
index.html        Página principal, configuración de contacto y textos en los dos idiomas
404.html          Página de error de GitHub Pages
css/estilos.css   Estilos (variables de color, modo oscuro, diseño adaptable)
js/app.js         Cambio de idioma, enlaces de contacto y animaciones de entrada
img/              Capturas de los proyectos destacados (ver img/README.md)
favicon.svg       Icono del sitio
tests/            Pruebas con pytest (solo biblioteca estándar)
```

## Cómo se actualiza

### Correo y LinkedIn

Están en **un solo sitio**: el bloque marcado `CONTACTO` al final de `index.html`.

```html
<script type="application/json" id="config-contacto">
{
  "correo": "CORREO_PENDIENTE",
  "linkedin": "LINKEDIN_PENDIENTE"
}
</script>
```

Sustituye `CORREO_PENDIENTE` por la dirección de correo y `LINKEDIN_PENDIENTE` por la URL
completa del perfil (empezando por `https://`). Mientras un valor diga `PENDIENTE`, ese enlace
no se muestra; el de GitHub siempre está visible.

### Capturas

Guarda las imágenes en `img/` con los nombres que indica [`img/README.md`](img/README.md)
(16:10, idealmente 1280 × 800 px). Hasta entonces la página muestra un marco decorativo del mismo
tamaño y oculta la imagen que falta. `img/orquestador-ia.png` es también la imagen al compartir
el enlace en redes.

### Textos y traducciones

El HTML está escrito en español. Cada texto traducible lleva un atributo `data-i18n` (o
`data-i18n-alt`, `data-i18n-aria`, `data-i18n-content` para atributos) con una clave, y las dos
versiones están en el bloque `<script type="application/json" id="textos">` de `index.html`.
Al cambiar un texto, cámbialo en el HTML y en las tablas `es` y `en`: las pruebas avisan si
falta una traducción o si el HTML no coincide con la versión en español.

### Proyectos

Cada proyecto destacado es un `<article class="destacado">` y cada proyecto compacto un
`<article class="tarjeta">` dentro de `index.html`. Copia uno existente, cambia el enlace y añade
sus claves de traducción.

## Pruebas

Comprueban que el HTML esté bien formado, que existan todos los enlaces internos y recursos
locales (salvo las capturas pendientes), que cada `data-i18n` tenga traducción en los dos
idiomas, que todas las imágenes tengan `alt`, que los encabezados vayan en orden y que no se
cargue ningún recurso externo.

```bash
python -m pytest -q
python -m ruff check .
```

Solo hacen falta `pytest` y `ruff`; el sitio en sí no necesita Python.

## Ver en local

Abre `index.html` en el navegador, o sirve la carpeta para probar también `404.html` con rutas
absolutas:

```bash
python -m http.server 8000
```

## Licencia

[MIT](LICENSE) © 2026 Genaro Aurelio Antonio Pacheco.

## Uso y atribución

Puedes usar este código bajo la licencia MIT, también en proyectos comerciales. La condición es conservar el aviso de copyright y el texto de la licencia. Si te sirve, se agradece una mención con enlace a [este repositorio](https://github.com/Gaap72/gaap72.github.io).

Los archivos llevan un encabezado de autoría y un identificador de origen (`gaap72-fp-c1f2d8ba8c`) que solo sirve para reconocer copias: es texto fijo y no recopila ni envía datos. Más en [NOTICE](NOTICE) y [CITATION.cff](CITATION.cff).

---

## English

Portfolio site of **Genaro Aurelio Antonio Pacheco (Gaap72)**, a Python and TypeScript developer
based in Mérida, Yucatán, Mexico. It is published with GitHub Pages at
**https://gaap72.github.io/**.

### What it is

A single page, in Spanish with an English toggle, that presents featured projects, how I work,
the technologies I use and how to reach me.

- **Dependency-free HTML, CSS and JavaScript**: no frameworks, no CDNs, no external fonts and no
  trackers. It uses the system font stack.
- **Light and dark mode** that follow the operating system (`prefers-color-scheme`).
- **Responsive** from 360 px phones up to desktop.
- **Accessible**: "Skip to content" link, visible focus, alt text, ordered headings, and
  animations that turn off with `prefers-reduced-motion`.
- **Bilingual**: the header button switches all text, the `lang` attribute and the page title.
  Only the chosen language is stored, in `localStorage`. The link
  `https://gaap72.github.io/?lang=en` opens the site directly in English.
- **Ready to share**: per-language `title` and `meta description`, Open Graph, Twitter Card, a
  custom SVG favicon, `robots.txt`, `sitemap.xml` and a `404.html` page that matches the design.

### How to update it

- **Email and LinkedIn** live in one place: the `CONTACTO` block at the end of `index.html`.
  Replace `CORREO_PENDIENTE` with the email address and `LINKEDIN_PENDIENTE` with the full
  profile URL (starting with `https://`). While a value still says `PENDIENTE`, that link stays
  hidden; the GitHub link is always shown.
- **Screenshots** go in `img/` with the file names listed in [`img/README.md`](img/README.md)
  (16:10, ideally 1280 × 800 px). Until then, the page shows a decorative frame of the same size
  and hides the missing image. `img/orquestador-ia.png` is also the social sharing image.
- **Text and translations**: the HTML is written in Spanish. Every translatable text has a
  `data-i18n` attribute (or `data-i18n-alt`, `data-i18n-aria`, `data-i18n-content` for
  attributes) with a key, and both versions live in the
  `<script type="application/json" id="textos">` block in `index.html`. When you change a text,
  update the HTML and both the `es` and `en` tables; the tests flag missing translations or HTML
  that no longer matches the Spanish version.
- **Projects**: each featured project is an `<article class="destacado">` and each compact one an
  `<article class="tarjeta">` in `index.html`. Copy an existing one, change the link and add its
  translation keys.

### Tests

They check that the HTML is well formed, that every internal link and local asset exists (except
the pending screenshots), that every `data-i18n` key is translated in both languages, that all
images have `alt` text, that headings are in order and that no external resources are loaded.

```bash
python -m pytest -q
python -m ruff check .
```

Only `pytest` and `ruff` are needed; the site itself does not need Python. To preview it locally,
open `index.html` in a browser or run `python -m http.server 8000`.

### License

[MIT](LICENSE) © 2026 Genaro Aurelio Antonio Pacheco.

### Use and attribution

You may use this code under the MIT License, including in commercial projects, as long as you keep the copyright notice and the license text. If you find it useful, a mention linking to [this repository](https://github.com/Gaap72/gaap72.github.io) is appreciated.

Files carry an authorship header and an origin identifier (`gaap72-fp-c1f2d8ba8c`) whose only purpose is to recognize copies: it is fixed text and neither collects nor sends data. See [NOTICE](NOTICE) and [CITATION.cff](CITATION.cff).
