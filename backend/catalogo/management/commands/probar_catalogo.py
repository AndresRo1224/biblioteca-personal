"""Consulta cada catálogo externo con un título conocido y muestra lo que devuelve."""
import time

from django.core.management.base import BaseCommand

from catalogo.fuentes import FUENTES

EJEMPLOS = {"libro": "cien años de soledad", "pelicula": "interestelar", "videojuego": "minecraft"}


class Command(BaseCommand):
    help = "Verifica la conexión con los catálogos de libros, películas y videojuegos"

    def handle(self, *args, **opciones):
        for categoria, texto in EJEMPLOS.items():
            for fuente in FUENTES[categoria]:
                inicio = time.monotonic()
                try:
                    r = fuente.buscar(texto, 6)
                except Exception as e:
                    self.stdout.write(f"[catálogo] {categoria} · {fuente.nombre}: ERROR {e}")
                    continue
                ms = (time.monotonic() - inicio) * 1000
                primero = r[0] if r else {}
                self.stdout.write(f"[catálogo] {categoria} · {fuente.nombre}: {len(r)} resultados en {ms:.0f} ms · {primero}")
        variantes(self.stdout.write)


def variantes(escribir):
    """Diagnóstico temporal: compara parámetros de los catálogos desde el servidor."""
    from catalogo.fuentes import WIKIDATA, PELICULAS_WIKIDATA, ids, pedir_json

    def medir(nombre, url, params, contar):
        inicio = time.monotonic()
        try:
            r = pedir_json(url, params)
            escribir(f"[variante] {nombre}: {contar(r)} en {(time.monotonic() - inicio) * 1000:.0f} ms")
        except Exception as e:
            escribir(f"[variante] {nombre}: ERROR {e}")

    ol = "https://openlibrary.org/search.json"
    n_ol = lambda r: f"{len(r.get('docs', []))} docs, primero {r.get('docs', [{}])[0].get('title') if r.get('docs') else None}"
    medir("OL q+lang+editions", ol, {"q": "cien años de soledad", "lang": "es", "limit": 8, "fields": "title,editions,editions.title,editions.language"}, n_ol)
    medir("OL q simple", ol, {"q": "cien años de soledad", "limit": 8, "fields": "title,author_name,number_of_pages_median"}, n_ol)
    medir("OL title=", ol, {"title": "cien años de soledad", "limit": 8, "fields": "title,author_name,number_of_pages_median"}, n_ol)
    medir("OL q corto", ol, {"q": "cien", "limit": 8, "fields": "title"}, n_ol)
    it = "https://itunes.apple.com/search"
    n_it = lambda r: f"{r.get('resultCount')} · {[x.get('trackName') for x in r.get('results', [])][:3]}"
    for nombre, params in [
        ("iTunes co sin lang", {"term": "interestelar", "media": "movie", "country": "co"}),
        ("iTunes mx", {"term": "interestelar", "media": "movie", "country": "mx"}),
        ("iTunes us interstellar", {"term": "interstellar", "media": "movie", "country": "us"}),
        ("iTunes co coco", {"term": "coco", "media": "movie", "entity": "movie", "country": "co"}),
    ]:
        medir(nombre, it, params, n_it)
    cand = PELICULAS_WIKIDATA.candidatos("interestelar")
    ents = PELICULAS_WIKIDATA.entidades(cand, "labels|claims")
    for q, e in ents.items():
        if PELICULAS_WIKIDATA.tipos & set(ids(e, "P31")):
            escribir(f"[variante] Wikidata {q}: P31={ids(e, 'P31')} P57={ids(e, 'P57')} claves={sorted(e.get('claims', {}))[:12]}")
