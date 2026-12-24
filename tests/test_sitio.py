# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/gaap72.github.io · gaap72-fp-c1f2d8ba8c
"""Pruebas del sitio estático: HTML bien formado, enlaces, traducciones, accesibilidad y privacidad.

Solo usan la biblioteca estándar (html.parser), igual que el sitio, que no tiene dependencias.
"""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = ["index.html", "404.html"]

# Capturas que se añadirán más adelante; la página ya sabe mostrarse sin ellas.
CAPTURAS_PENDIENTES = {
    "img/orquestador-ia.png",
    "img/lector-cfdi.png",
    "img/pregunta-docs-web.png",
}

ELEMENTOS_VACIOS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "source", "track", "wbr",
}

# data-i18n-* -> atributo HTML que traduce.
ATRIBUTOS_I18N = {
    "data-i18n-alt": "alt",
    "data-i18n-aria": "aria-label",
    "data-i18n-content": "content",
}

# Atributos que cargan recursos (no son simples enlaces de navegación).
ATRIBUTOS_RECURSO = {
    "script": ["src"],
    "img": ["src", "srcset"],
    "source": ["src", "srcset"],
    "iframe": ["src"],
    "video": ["src", "poster"],
    "audio": ["src"],
    "embed": ["src"],
    "object": ["data"],
    "track": ["src"],
}
# rel de <link> que solo describen la página y no descargan nada.
REL_SIN_DESCARGA = {"canonical", "alternate"}

EXTERNO = re.compile(r"^(?:[a-z][a-z0-9+.-]*:)?//", re.IGNORECASE)


class Elemento:
    def __init__(self, etiqueta: str, atributos: dict[str, str | None], linea: int,
                 padre: Elemento | None):
        self.etiqueta = etiqueta
        self.atributos = atributos
        self.linea = linea
        self.padre = padre
        self.texto: list[str] = []  # solo el texto directo
        self.hijos = 0

    def attr(self, nombre: str) -> str:
        return self.atributos.get(nombre) or ""

    def texto_normalizado(self) -> str:
        return " ".join("".join(self.texto).split())

    def dentro_de(self, etiqueta: str, clase: str) -> bool:
        nodo = self.padre
        while nodo:
            if nodo.etiqueta == etiqueta and clase in nodo.attr("class").split():
                return True
            nodo = nodo.padre
        return False


class Analizador(HTMLParser):
    """Recorre el HTML, comprueba que cada etiqueta se cierre en orden y guarda los elementos."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.pila: list[Elemento] = []
        self.elementos: list[Elemento] = []
        self.errores: list[str] = []
        self.doctype = False

    def handle_decl(self, decl: str) -> None:
        if decl.lower() == "doctype html":
            self.doctype = True

    def _nuevo(self, etiqueta: str, atributos: list[tuple[str, str | None]]) -> Elemento:
        padre = self.pila[-1] if self.pila else None
        elemento = Elemento(etiqueta, dict(atributos), self.getpos()[0], padre)
        if padre:
            padre.hijos += 1
        self.elementos.append(elemento)
        return elemento

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        elemento = self._nuevo(tag, attrs)
        if tag not in ELEMENTOS_VACIOS:
            self.pila.append(elemento)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in ELEMENTOS_VACIOS:
            self.errores.append(f"línea {self.getpos()[0]}: <{tag}/> no puede autocerrarse")
        self._nuevo(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        linea = self.getpos()[0]
        if tag in ELEMENTOS_VACIOS:
            self.errores.append(f"línea {linea}: </{tag}> sobra, <{tag}> no tiene cierre")
        elif not self.pila:
            self.errores.append(f"línea {linea}: </{tag}> sin etiqueta de apertura")
        elif self.pila[-1].etiqueta != tag:
            abierto = self.pila[-1]
            self.errores.append(
                f"línea {linea}: </{tag}> cierra <{abierto.etiqueta}> de la línea {abierto.linea}"
            )
        else:
            self.pila.pop()

    def handle_data(self, data: str) -> None:
        if self.pila:
            self.pila[-1].texto.append(data)

    def close(self) -> None:
        super().close()
        for abierto in self.pila:
            self.errores.append(f"<{abierto.etiqueta}> de la línea {abierto.linea} sin cerrar")


def analizar(pagina: str) -> Analizador:
    analizador = Analizador()
    analizador.feed((RAIZ / pagina).read_text(encoding="utf-8"))
    analizador.close()
    return analizador


def json_incrustado(pagina: str, identificador: str) -> dict:
    for elemento in analizar(pagina).elementos:
        if elemento.etiqueta == "script" and elemento.attr("id") == identificador:
            return json.loads("".join(elemento.texto))
    raise AssertionError(f"Falta <script id={identificador!r}> en {pagina}")


def ids(analizador: Analizador) -> set[str]:
    return {e.attr("id") for e in analizador.elementos if e.attr("id")}


def resolver(pagina: str, url: str) -> Path:
    ruta = unquote(urlsplit(url).path)
    base = RAIZ if ruta.startswith("/") else (RAIZ / pagina).parent
    destino = base / ruta.lstrip("/")
    if ruta == "" or ruta.endswith("/"):
        destino = destino / "index.html"
    return destino


def es_navegacion_externa(url: str) -> bool:
    return bool(EXTERNO.match(url)) or url.startswith(("mailto:", "tel:"))


# ---------- HTML bien formado ----------

@pytest.mark.parametrize("pagina", PAGINAS)
def test_html_bien_formado(pagina):
    analizador = analizar(pagina)
    assert analizador.doctype, f"{pagina}: falta <!doctype html>"
    assert not analizador.errores, "\n".join(analizador.errores)


@pytest.mark.parametrize("pagina", PAGINAS)
def test_estructura_basica(pagina):
    elementos = analizar(pagina).elementos
    html = next(e for e in elementos if e.etiqueta == "html")
    assert html.attr("lang") == "es"
    assert any(e.etiqueta == "title" and e.texto_normalizado() for e in elementos)
    assert any(e.etiqueta == "meta" and e.attr("name") == "viewport" for e in elementos)
    assert any(e.etiqueta == "main" and e.attr("id") == "contenido" for e in elementos)
    salto = next(e for e in elementos if "saltar" in e.attr("class").split())
    assert salto.attr("href") == "#contenido", "«saltar al contenido» debe ir a #contenido"


@pytest.mark.parametrize("pagina", PAGINAS)
def test_ids_unicos(pagina):
    vistos = [e.attr("id") for e in analizar(pagina).elementos if e.attr("id")]
    repetidos = {i for i in vistos if vistos.count(i) > 1}
    assert not repetidos, f"ids repetidos: {repetidos}"


# ---------- Enlaces y recursos ----------

@pytest.mark.parametrize("pagina", PAGINAS)
def test_enlaces_internos_y_recursos_existen(pagina):
    analizador = analizar(pagina)
    anclas = ids(analizador)
    rotos = []
    for elemento in analizador.elementos:
        for nombre in ("href", "src"):
            url = elemento.attr(nombre)
            if not url or es_navegacion_externa(url):
                continue
            if url.startswith("#"):
                if url[1:] not in anclas:
                    rotos.append(f"{url} (ancla inexistente)")
                continue
            destino = resolver(pagina, url)
            relativo = destino.relative_to(RAIZ).as_posix()
            if relativo not in CAPTURAS_PENDIENTES and not destino.is_file():
                rotos.append(url)
    assert not rotos, f"{pagina}: enlaces o recursos rotos: {rotos}"


def test_recursos_de_css_existen():
    for hoja in RAIZ.glob("css/*.css"):
        for url in re.findall(r"url\(\s*['\"]?([^'\")]+)", hoja.read_text(encoding="utf-8")):
            if url.startswith("data:"):
                continue
            assert (hoja.parent / url).is_file(), f"{hoja.name}: no existe {url}"


@pytest.mark.parametrize("pagina", PAGINAS)
def test_sin_recursos_externos_en_html(pagina):
    externos = []
    for elemento in analizar(pagina).elementos:
        nombres = list(ATRIBUTOS_RECURSO.get(elemento.etiqueta, []))
        if elemento.etiqueta == "link" and not set(elemento.attr("rel").split()) & REL_SIN_DESCARGA:
            nombres.append("href")
        for nombre in nombres:
            if EXTERNO.match(elemento.attr(nombre)):
                externos.append(f"<{elemento.etiqueta} {nombre}={elemento.attr(nombre)}>")
        if "url(" in elemento.attr("style"):
            externos.append(f"<{elemento.etiqueta} style> con url()")
    assert not externos, f"{pagina}: recursos externos: {externos}"


def test_sin_recursos_externos_en_css_y_js():
    for hoja in RAIZ.glob("css/*.css"):
        contenido = hoja.read_text(encoding="utf-8")
        assert "@import" not in contenido, hoja.name
        assert not re.search(r"url\(\s*['\"]?(?:https?:)?//", contenido), hoja.name
    for script in RAIZ.glob("js/*.js"):
        contenido = script.read_text(encoding="utf-8")
        # La única URL permitida es la de la firma de autoría (texto, no carga nada).
        contenido = contenido.replace("https://github.com/Gaap72/gaap72.github.io", "")
        assert not re.search(r"https?://", contenido), f"{script.name}: contiene una URL"
        for llamada in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "import("):
            assert llamada not in contenido, f"{script.name}: usa {llamada}"


# ---------- Traducciones ----------

def claves_usadas() -> set[str]:
    usadas = set()
    for elemento in analizar("index.html").elementos:
        for nombre in ("data-i18n", *ATRIBUTOS_I18N):
            if elemento.attr(nombre):
                usadas.add(elemento.attr(nombre))
    return usadas


def test_traducciones_completas_en_los_dos_idiomas():
    textos = json_incrustado("index.html", "textos")
    assert set(textos) == {"es", "en"}
    assert set(textos["es"]) == set(textos["en"]), (
        f"claves distintas: {set(textos['es']) ^ set(textos['en'])}"
    )
    for idioma, tabla in textos.items():
        vacias = [clave for clave, valor in tabla.items() if not str(valor).strip()]
        assert not vacias, f"{idioma}: textos vacíos {vacias}"

    usadas = claves_usadas()
    assert usadas, "no hay textos marcados con data-i18n"
    assert not usadas - set(textos["es"]), f"sin traducción: {usadas - set(textos['es'])}"
    assert not set(textos["es"]) - usadas, f"traducciones sin usar: {set(textos['es']) - usadas}"


def test_texto_del_html_coincide_con_el_espanol():
    """El HTML base está en español: debe coincidir con la tabla 'es' para poder volver a él."""
    es = json_incrustado("index.html", "textos")["es"]
    for elemento in analizar("index.html").elementos:
        clave = elemento.attr("data-i18n")
        if clave:
            assert elemento.hijos == 0, f"[data-i18n={clave}] no debe tener etiquetas dentro"
            assert elemento.texto_normalizado() == es[clave], f"texto distinto en {clave}"
        for origen, destino in ATRIBUTOS_I18N.items():
            clave = elemento.attr(origen)
            if clave:
                assert elemento.attr(destino) == es[clave], f"{destino} distinto en {clave}"


def test_titulo_y_descripcion_por_idioma():
    textos = json_incrustado("index.html", "textos")
    for idioma in ("es", "en"):
        assert "Gaap72" in textos[idioma]["meta.titulo"]
        assert 50 <= len(textos[idioma]["meta.descripcion"]) <= 200
    elementos = analizar("index.html").elementos
    titulo = next(e for e in elementos if e.etiqueta == "title")
    assert titulo.attr("data-i18n") == "meta.titulo"
    descripcion = next(e for e in elementos if e.attr("name") == "description")
    assert descripcion.attr("data-i18n-content") == "meta.descripcion"


# ---------- Accesibilidad ----------

@pytest.mark.parametrize("pagina", PAGINAS)
def test_imagenes_con_alt(pagina):
    for elemento in analizar(pagina).elementos:
        if elemento.etiqueta != "img":
            continue
        assert "alt" in elemento.atributos, f"<img src={elemento.attr('src')}> sin alt"
        decorativa = elemento.attr("aria-hidden") == "true"
        assert decorativa or elemento.attr("alt").strip(), f"{elemento.attr('src')}: alt vacío"


@pytest.mark.parametrize("pagina", PAGINAS)
def test_encabezados_en_orden(pagina):
    niveles = [int(e.etiqueta[1]) for e in analizar(pagina).elementos
               if re.fullmatch(r"h[1-6]", e.etiqueta)]
    assert niveles.count(1) == 1, "debe haber un solo h1"
    assert niveles[0] == 1, "el primer encabezado debe ser h1"
    for anterior, actual in zip(niveles[:-1], niveles[1:], strict=True):
        assert actual <= anterior + 1, f"salto de h{anterior} a h{actual}"


def test_capturas_pendientes_tienen_respaldo():
    capturas = [e for e in analizar("index.html").elementos
                if e.etiqueta == "img" and e.attr("src") in CAPTURAS_PENDIENTES]
    assert {e.attr("src") for e in capturas} == CAPTURAS_PENDIENTES
    for imagen in capturas:
        assert imagen.attr("onerror"), f"{imagen.attr('src')}: falta onerror"
        assert imagen.attr("width") and imagen.attr("height"), "faltan width y height"
        assert imagen.dentro_de("figure", "captura"), "la captura debe ir en figure.captura"


# ---------- Contacto, SEO y privacidad ----------

def test_contacto_en_un_solo_sitio():
    contacto = json_incrustado("index.html", "config-contacto")
    assert set(contacto) == {"correo", "linkedin"}
    sitio = "".join(
        archivo.read_text(encoding="utf-8")
        for patron in ("*.html", "js/*.js", "css/*.css")
        for archivo in RAIZ.glob(patron)
    )
    for marcador in ("CORREO_PENDIENTE", "LINKEDIN_PENDIENTE"):
        assert sitio.count(marcador) <= 2, f"{marcador} debe estar en un solo bloque"


def test_compartir_y_seo():
    elementos = analizar("index.html").elementos
    meta = {e.attr("property") or e.attr("name"): e.attr("content")
            for e in elementos if e.etiqueta == "meta"}
    assert meta["og:image"] == "https://gaap72.github.io/img/orquestador-ia.png"
    assert meta["twitter:card"] == "summary_large_image"
    for clave in ("og:title", "og:description", "og:url", "twitter:title", "twitter:image"):
        assert meta.get(clave), f"falta {clave}"
    assert any(e.etiqueta == "link" and e.attr("rel") == "icon"
               and e.attr("href") == "favicon.svg" for e in elementos)
    robots = (RAIZ / "robots.txt").read_text(encoding="utf-8")
    assert "Sitemap: https://gaap72.github.io/sitemap.xml" in robots
    assert (RAIZ / "sitemap.xml").is_file()


def test_sin_datos_privados():
    ruta_windows = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]", re.IGNORECASE)
    correo = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.IGNORECASE)
    extensiones = {".html", ".css", ".js", ".md", ".txt", ".xml", ".svg", ".toml", ".py"}
    for archivo in RAIZ.rglob("*"):
        if archivo.suffix not in extensiones or ".venv" in archivo.parts:
            continue
        contenido = archivo.read_text(encoding="utf-8")
        if archivo == RAIZ / "index.html":
            # El correo de contacto público es intencionado y solo puede estar en su bloque.
            publico = json_incrustado("index.html", "config-contacto")["correo"]
            contenido = contenido.replace(f'"correo": "{publico}"', "")
        assert not ruta_windows.search(contenido), f"{archivo.name}: ruta de usuario de Windows"
        assert not correo.search(contenido), f"{archivo.name}: contiene un correo"
