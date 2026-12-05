import time
from unittest import mock

from django.core.cache import cache
from django.test import SimpleTestCase
from rest_framework.test import APIClient

from persistencia.conexion import ConexionMongoDB

from . import fuentes
from .fuentes import Carrera, ErrorFuente, OpenLibrary, genero_libro, limpiar_genero
from .servicio import ServicioCatalogo

OPEN_LIBRARY = {"numFound": 2, "docs": [
    {"key": "/works/OL274505W", "title": "Cien años de soledad", "author_name": ["Gabriel García Márquez"],
     "first_publish_year": 1967, "number_of_pages_median": 417, "cover_i": 12345,
     "subject": ["Fiction", "Magic realism", "History", "Colombia"],
     "editions": {"numFound": 1, "docs": [{"key": "/books/OL1M", "title": "Cien años de soledad", "language": ["spa"]}]}},
    {"key": "/works/OL1W", "title": "Le Petit Prince", "author_name": ["Antoine de Saint-Exupéry"],
     "first_publish_year": 1943, "subject": ["Juvenile fiction", "Fables", "Children's fiction"],
     "editions": {"docs": [{"title": "El principito", "language": ["spa"]}]}},
    {"key": "/works/OL2W"},
]}

def entidad(qid, etiqueta_es, **claims):
    def declaracion(v):
        valor = {"id": v} if isinstance(v, str) and v.startswith("Q") else v
        return {"mainsnak": {"datavalue": {"value": valor}}, "rank": "normal"}
    return {"id": qid, "labels": {"es": {"language": "es", "value": etiqueta_es}} if etiqueta_es else {},
            "claims": {p: [declaracion(v) for v in vs] for p, vs in claims.items()}}


def wikidata_falso(url, parametros):
    if parametros["action"] == "wbsearchentities":
        return {"search": [{"id": "Q49740"}, {"id": "Q1"}, {"id": "Q49740"}]}
    if parametros["props"] == "labels|claims":
        return {"entities": {
            "Q49740": entidad("Q49740", "Minecraft", P31=["Q7889"], P178=["Q2"], P136=["Q3"],
                              P400=["Q4", "Q5"], P577=[{"time": "+2011-11-18T00:00:00Z"}, {"time": "+2009-05-17T00:00:00Z"}],
                              P18=["Minecraft logo.png"]),
            "Q1": entidad("Q1", "Minecraft (libro)", P31=["Q571"]),
        }}
    return {"entities": {
        "Q2": entidad("Q2", "Mojang Studios"), "Q3": entidad("Q3", "videojuego de supervivencia"),
        "Q4": entidad("Q4", "Microsoft Windows"), "Q5": entidad("Q5", "Nintendo Switch"),
    }}


class FuentesTests(SimpleTestCase):
    def test_open_library_prefiere_el_titulo_en_espanol(self):
        with mock.patch.object(fuentes, "pedir_json", return_value=OPEN_LIBRARY):
            r = OpenLibrary().buscar("cien", 6)
        self.assertEqual(len(r), 2)
        self.assertEqual(r[0], {"titulo": "Cien años de soledad", "creador": "Gabriel García Márquez", "anio": 1967,
                                "genero": "Realismo mágico", "fuente": "Open Library", "total_paginas": 417,
                                "imagen": "https://covers.openlibrary.org/b/id/12345-M.jpg"})
        self.assertEqual((r[1]["titulo"], r[1]["genero"]), ("El principito", "Fábula"))
        self.assertNotIn("total_paginas", r[1])

    def test_wikidata_filtra_por_tipo_y_completa_los_nombres(self):
        with mock.patch.object(fuentes, "pedir_json", side_effect=wikidata_falso):
            r = fuentes.VIDEOJUEGOS_WIKIDATA.buscar("minecraft", 6)
        self.assertEqual(len(r), 1)
        self.assertEqual({k: r[0][k] for k in ("titulo", "creador", "anio", "genero", "plataforma")},
                         {"titulo": "Minecraft", "creador": "Mojang Studios", "anio": 2009,
                          "genero": "Supervivencia", "plataforma": "Windows, Nintendo Switch"})
        self.assertIn("Special:FilePath/Minecraft_logo.png", r[0]["imagen"])

    def test_wikidata_peliculas_toma_la_duracion_y_el_nombre_mul(self):
        pelicula = entidad("Q9", "Coco", P31=["Q202866"], P57=["Q8"],
                           P2047=[{"amount": "+105", "unit": "http://www.wikidata.org/entity/Q7727"}])
        director = {"id": "Q8", "labels": {"mul": {"language": "mul", "value": "Lee Unkrich"}}}
        respuestas = [{"search": [{"id": "Q9"}]}, {"search": []}, {"entities": {"Q9": pelicula}}, {"entities": {"Q8": director}}]
        with mock.patch.object(fuentes, "pedir_json", side_effect=respuestas):
            r = fuentes.PELICULAS_WIKIDATA.buscar("coco", 6)
        self.assertEqual((r[0]["titulo"], r[0]["creador"], r[0]["duracion_minutos"]), ("Coco", "Lee Unkrich", 105))

    def test_wikidata_libros_toma_las_paginas(self):
        libro = entidad("Q7", "Rayuela", P31=["Q8261"], P1104=[{"amount": "+600", "unit": "1"}])
        respuestas = [{"search": [{"id": "Q7"}]}, {"search": []}, {"entities": {"Q7": libro}}]
        with mock.patch.object(fuentes, "pedir_json", side_effect=respuestas):
            r = fuentes.LIBROS_WIKIDATA.buscar("rayuela", 6)
        self.assertEqual((r[0]["titulo"], r[0]["total_paginas"]), ("Rayuela", 600))

    def test_carrera_usa_el_principal_si_responde_a_tiempo(self):
        carrera = Carrera(FuenteFalsa("A", [s("Uno")]), FuenteFalsa("B", [s("Dos")]), espera=1)
        self.assertEqual(carrera.buscar("x", 6)[0]["titulo"], "Uno")

    def test_carrera_usa_el_respaldo_si_el_principal_tarda_o_falla(self):
        lenta = FuenteFalsa("A", [s("Uno")], demora=0.5)
        self.assertEqual(Carrera(lenta, FuenteFalsa("B", [s("Dos")]), espera=0.1).buscar("x", 6)[0]["titulo"], "Dos")
        caida = FuenteFalsa("A", ErrorFuente("caída"))
        self.assertEqual(Carrera(caida, FuenteFalsa("B", [s("Dos")]), espera=1).buscar("x", 6)[0]["titulo"], "Dos")
        vacia = FuenteFalsa("A", [])
        self.assertEqual(Carrera(vacia, FuenteFalsa("B", [s("Dos")]), espera=1).buscar("x", 6)[0]["titulo"], "Dos")

    def test_generos(self):
        self.assertEqual(genero_libro(["Juvenile fiction", "Fables"]), "Fábula")
        self.assertEqual(genero_libro(["Fiction", "History"]), "Ficción")
        self.assertEqual(genero_libro(["Zzz"]), "")
        self.assertEqual(limpiar_genero("película dramática"), "Drama")
        self.assertEqual(limpiar_genero("película de ciencia ficción"), "Ciencia ficción")

    def test_error_de_red(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("sin red")):
            with self.assertRaises(ErrorFuente):
                fuentes.pedir_json("https://ejemplo.org/api", {"q": "x"})


class FuenteFalsa:
    def __init__(self, nombre, resultado, demora=0):
        self.nombre, self.resultado, self.llamadas, self.demora = nombre, resultado, 0, demora

    def buscar(self, texto, limite):
        self.llamadas += 1
        time.sleep(self.demora)
        if isinstance(self.resultado, Exception):
            raise self.resultado
        return self.resultado


def s(titulo, creador=""):
    return {"titulo": titulo, "creador": creador, "anio": None, "genero": "", "imagen": "", "fuente": "x"}


class ServicioTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def test_usa_la_siguiente_fuente_si_la_primera_falla(self):
        caida, respaldo = FuenteFalsa("A", ErrorFuente("caída")), FuenteFalsa("B", [s("Coco"), s("Coco"), s("Coco 2")])
        r = ServicioCatalogo({"pelicula": [caida, respaldo]}).buscar("pelicula", "  coco ")
        self.assertEqual([x["titulo"] for x in r], ["Coco", "Coco 2"])

    def test_guarda_en_cache(self):
        fuente = FuenteFalsa("A", [s("Rayuela")])
        servicio = ServicioCatalogo({"libro": [fuente]})
        servicio.buscar("libro", "Rayuela")
        servicio.buscar("libro", "rayuela")
        self.assertEqual(fuente.llamadas, 1)

    def test_sin_respuesta_devuelve_lista_vacia(self):
        r = ServicioCatalogo({"libro": [FuenteFalsa("A", ValueError("formato"))]}).buscar("libro", "x y")
        self.assertEqual(r, [])


class EndpointTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        ConexionMongoDB.reiniciar()
        self.c = APIClient()
        r = self.c.post("/api/auth/registro/", {"nombre": "Ana", "correo": "ana@correo.com", "contrasena": "secreta123"}, format="json")
        self.c.credentials(HTTP_AUTHORIZATION=f"Bearer {r.json()['access']}")

    def test_requiere_token(self):
        self.assertEqual(APIClient().get("/api/catalogo/buscar/", {"categoria": "libro", "q": "rayuela"}).status_code, 401)

    def test_valida_la_consulta(self):
        r = self.c.get("/api/catalogo/buscar/", {"categoria": "serie", "q": "a"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.json()), {"categoria", "q"})

    def test_busca(self):
        with mock.patch.object(ServicioCatalogo, "buscar", return_value=[s("Rayuela", "Julio Cortázar")]) as buscar:
            r = self.c.get("/api/catalogo/buscar/", {"categoria": "libro", "q": "rayuela"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["resultados"][0]["titulo"], "Rayuela")
        buscar.assert_called_once_with("libro", "rayuela")
