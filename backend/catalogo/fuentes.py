"""Catálogos públicos que se consultan para sugerir títulos mientras el usuario escribe:
Open Library para libros y Wikidata para libros, películas y videojuegos.

Cada fuente traduce la respuesta de su catálogo a un mismo formato de sugerencia (patrón Adapter):
titulo, creador, anio, genero, imagen, fuente y, según la categoría, total_paginas,
duracion_minutos o plataforma. Ninguna requiere clave de acceso.
"""
import json
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

AGENTE = "BibliotecaPersonal/1.0 (https://github.com/AndresRo1224/biblioteca-personal)"
ESPERA = 5  # segundos como máximo por consulta


class ErrorFuente(Exception):
    """El catálogo no respondió a tiempo, respondió con error o con un formato inesperado."""


def pedir_json(url, parametros):
    direccion = f"{url}?{urllib.parse.urlencode(parametros)}"
    peticion = urllib.request.Request(direccion, headers={"User-Agent": AGENTE, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(peticion, timeout=ESPERA) as respuesta:
            return json.loads(respuesta.read().decode("utf-8"))
    except Exception as e:  # red, HTTP o JSON inválido
        raise ErrorFuente(f"{urllib.parse.urlsplit(url).netloc}: {e}") from e


def anio_de(valor):
    """Toma el año de '2014-11-07T08:00:00Z', '+2011-11-18T00:00:00Z', 'May 1967' o 1967."""
    m = re.search(r"(\d{4})", str(valor or ""))
    return int(m.group(1)) if m else None


def recortar(texto, n):
    texto = " ".join(str(texto or "").split())
    return texto if len(texto) <= n else texto[: n - 1].rstrip() + "…"


def sugerencia(fuente, titulo, creador="", anio=None, genero="", imagen="", **propios):
    datos = {"titulo": recortar(titulo, 150), "creador": recortar(creador, 120), "anio": anio,
             "genero": recortar(genero, 60), "imagen": imagen or "", "fuente": fuente}
    datos.update({k: v for k, v in propios.items() if v not in (None, "")})
    return datos


# ---------- libros ----------

# Palabras clave de los temas de un libro (en inglés o en español) y el género que se muestra.
# Se revisan en este orden: primero los géneros concretos y al final los generales.
GENEROS_LIBRO = [
    ("magic realism", "Realismo mágico"), ("realismo mágico", "Realismo mágico"),
    ("science fiction", "Ciencia ficción"), ("ciencia ficción", "Ciencia ficción"),
    ("fantasy", "Fantasía"), ("fantasía", "Fantasía"), ("horror", "Terror"), ("terror", "Terror"),
    ("detective", "Policiaca"), ("mystery", "Misterio"), ("misterio", "Misterio"),
    ("thriller", "Suspenso"), ("suspense", "Suspenso"), ("romance", "Romance"), ("love stories", "Romance"),
    ("fables", "Fábula"), ("fábula", "Fábula"), ("poetry", "Poesía"), ("poesía", "Poesía"),
    ("comics", "Cómic"), ("graphic novel", "Novela gráfica"), ("short stories", "Cuento"), ("cuentos", "Cuento"),
    ("biography", "Biografía"), ("biografía", "Biografía"), ("autobiography", "Autobiografía"),
    ("juvenile", "Juvenil"), ("young adult", "Juvenil"), ("children", "Infantil"), ("infantil", "Infantil"),
    ("drama", "Drama"), ("self-help", "Autoayuda"), ("autoayuda", "Autoayuda"), ("philosophy", "Filosofía"),
    ("novela", "Novela"), ("fiction", "Ficción"), ("ficción", "Ficción"),
    ("history", "Historia"), ("historia", "Historia"), ("science", "Ciencia"), ("ciencia", "Ciencia"),
]


def genero_libro(temas):
    temas = [str(t).lower() for t in (temas or [])]
    for clave, genero in GENEROS_LIBRO:
        if any(clave in t for t in temas):
            return genero
    return ""


class OpenLibrary:
    nombre = "Open Library"
    URL = "https://openlibrary.org/search.json"
    CAMPOS = ("key,title,author_name,first_publish_year,number_of_pages_median,subject,cover_i,"
              "editions,editions.title,editions.language")

    def buscar(self, texto, limite):
        datos = pedir_json(self.URL, {"q": texto, "lang": "es", "limit": limite * 2, "fields": self.CAMPOS})
        salida = []
        for d in datos.get("docs", []):
            ediciones = (d.get("editions") or {}).get("docs") or []
            en_espanol = next((e for e in ediciones if "spa" in (e.get("language") or [])), {})
            titulo = en_espanol.get("title") or d.get("title")
            if not titulo:
                continue
            portada = f"https://covers.openlibrary.org/b/id/{d['cover_i']}-M.jpg" if d.get("cover_i") else ""
            salida.append(sugerencia(self.nombre, titulo, (d.get("author_name") or [""])[0], d.get("first_publish_year"),
                                     genero_libro(d.get("subject")), portada,
                                     total_paginas=d.get("number_of_pages_median")))
        return salida


# ---------- Wikidata ----------

WIKIDATA = "https://www.wikidata.org/w/api.php"
MINUTOS_POR_UNIDAD = {"Q7727": 1, "Q11574": 1 / 60, "Q25235": 60}  # minuto, segundo, hora
PREFIJOS_GENERO = ("videojuego de ", "videojuego ", "juego de ", "película de ", "película ", "cine de ")
GENERO_ADJETIVO = {"dramática": "Drama", "cómica": "Comedia", "de animación": "Animación", "animada": "Animación",
                   "bélica": "Bélico", "musical": "Musical", "biográfica": "Biográfico"}


def valores(entidad, propiedad):
    salida = []
    for d in entidad.get("claims", {}).get(propiedad, []):
        if d.get("rank") == "deprecated":
            continue
        valor = d.get("mainsnak", {}).get("datavalue", {}).get("value")
        if valor is not None:
            salida.append(valor)
    return salida


def ids(entidad, propiedad):
    return [v["id"] for v in valores(entidad, propiedad) if isinstance(v, dict) and "id" in v]


def etiqueta(entidad, solo_espanol=False):
    """Nombre en español; si no hay, el nombre común a varios idiomas ("mul") y, por último, en inglés."""
    nombres = entidad.get("labels", {})
    elegido = nombres.get("es") or nombres.get("mul") or ({} if solo_espanol else nombres.get("en")) or {}
    return elegido.get("value", "")


def limpiar_genero(texto):
    t = texto.strip()
    for prefijo in PREFIJOS_GENERO:
        if t.lower().startswith(prefijo):
            t = t[len(prefijo):]
            break
    t = GENERO_ADJETIVO.get(t.lower(), t)
    return t[:1].upper() + t[1:]


def nombre_plataforma(texto):
    return {"Microsoft Windows": "Windows"}.get(texto, texto)


class Wikidata:
    def __init__(self, tipos, creador, propio):
        self.nombre = "Wikidata"
        self.tipos = set(tipos)       # valores aceptados de P31 (instancia de)
        self.creador = creador        # P57 director, P178 desarrollador
        self.propio = propio          # "total_paginas", "duracion_minutos" o "plataforma"

    def candidatos(self, texto):
        vistos = []
        for idioma in ("es", "en"):
            r = pedir_json(WIKIDATA, {"action": "wbsearchentities", "search": texto, "language": idioma,
                                      "uselang": "es", "type": "item", "limit": 20, "format": "json"})
            for x in r.get("search", []):
                if x.get("id") and x["id"] not in vistos:
                    vistos.append(x["id"])
        return vistos[:50]

    def entidades(self, lista, props):
        if not lista:
            return {}
        r = pedir_json(WIKIDATA, {"action": "wbgetentities", "ids": "|".join(lista), "props": props,
                                  "languages": "es|mul|en", "format": "json"})
        return r.get("entities", {})

    def buscar(self, texto, limite):
        encontradas = self.entidades(self.candidatos(texto), "labels|claims")
        elegidas = [e for e in encontradas.values() if self.tipos & set(ids(e, "P31")) and etiqueta(e)][:limite]
        referencias = []
        for e in elegidas:
            referencias += ids(e, self.creador)[:2] + ids(e, "P136")[:2]
            if self.propio == "plataforma":
                referencias += ids(e, "P400")[:4]
        nombres = self.entidades(list(dict.fromkeys(referencias))[:50], "labels")

        salida = []
        for e in elegidas:
            creadores = [etiqueta(nombres.get(i, {})) for i in ids(e, self.creador)[:2]]
            generos = [etiqueta(nombres.get(i, {}), solo_espanol=True) for i in ids(e, "P136")[:2]]
            anios = [anio_de(v.get("time")) for v in valores(e, "P577") if isinstance(v, dict)]
            anios = [a for a in anios if a]
            imagen = next(iter(valores(e, "P18")), "")
            if imagen:
                imagen = ("https://commons.wikimedia.org/wiki/Special:FilePath/"
                          f"{urllib.parse.quote(imagen.replace(' ', '_'))}?width=120")
            propios = {}
            if self.propio == "total_paginas":
                paginas = [abs(float(v["amount"])) for v in valores(e, "P1104") if isinstance(v, dict) and v.get("amount")]
                propios["total_paginas"] = round(paginas[0]) if paginas else None
            elif self.propio == "duracion_minutos":
                for v in valores(e, "P2047"):
                    factor = MINUTOS_POR_UNIDAD.get(str(v.get("unit", "")).rsplit("/", 1)[-1])
                    if factor:
                        propios["duracion_minutos"] = round(abs(float(v["amount"])) * factor)
                        break
            else:
                plataformas = [nombre_plataforma(etiqueta(nombres.get(i, {}))) for i in ids(e, "P400")[:4]]
                propios["plataforma"] = recortar(", ".join(p for p in plataformas if p), 60)
            salida.append(sugerencia(self.nombre, etiqueta(e), ", ".join(c for c in creadores if c),
                                     min(anios) if anios else None,
                                     limpiar_genero(next((g for g in generos if g), "")), imagen, **propios))
        return salida


class Carrera:
    """Consulta dos catálogos a la vez. Usa el principal si responde a tiempo y con resultados;
    si tarda más de `espera` segundos o no encuentra nada, usa lo que trajo el respaldo."""

    def __init__(self, principal, respaldo, espera):
        self.principal, self.respaldo, self.espera = principal, respaldo, espera
        self.nombre = f"{principal.nombre} o {respaldo.nombre}"

    def buscar(self, texto, limite):
        hilos = ThreadPoolExecutor(max_workers=2)
        try:
            principal = hilos.submit(self.principal.buscar, texto, limite)
            respaldo = hilos.submit(self.respaldo.buscar, texto, limite)
            try:
                resultados = principal.result(timeout=self.espera)
                if resultados:
                    return resultados
            except Exception:  # tardó más de la espera o falló
                pass
            return respaldo.result(timeout=ESPERA * 3)
        finally:
            hilos.shutdown(wait=False)


LIBROS_WIKIDATA = Wikidata(
    tipos=["Q7725634", "Q571", "Q8261", "Q47461344", "Q149537", "Q1279564", "Q725377", "Q8274", "Q5185279"],
    creador="P50", propio="total_paginas")  # obra literaria, libro, novela, obra escrita, novela corta, cuentos, novela gráfica, manga, poema
PELICULAS_WIKIDATA = Wikidata(
    tipos=["Q11424", "Q24869", "Q202866", "Q29168811", "Q506240", "Q24862"],  # película, largometraje, animada…
    creador="P57", propio="duracion_minutos")
VIDEOJUEGOS_WIKIDATA = Wikidata(tipos=["Q7889"], creador="P178", propio="plataforma")

# Open Library trae el número de páginas, pero a veces tarda; Wikidata responde en uno o dos segundos.
FUENTES = {
    "libro": [Carrera(OpenLibrary(), LIBROS_WIKIDATA, espera=4)],
    "pelicula": [PELICULAS_WIKIDATA],
    "videojuego": [VIDEOJUEGOS_WIKIDATA],
}
