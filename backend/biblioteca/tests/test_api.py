from django.test import SimpleTestCase
from rest_framework.test import APIClient

from persistencia.conexion import ConexionMongoDB


class ApiTests(SimpleTestCase):
    def setUp(self):
        ConexionMongoDB.reiniciar()
        self.c = self.cliente("ana@correo.com")

    def cliente(self, correo):
        c = APIClient()
        r = c.post("/api/auth/registro/", {"nombre": "Ana", "correo": correo, "contrasena": "secreta123"}, format="json")
        self.assertEqual(r.status_code, 201)
        c.credentials(HTTP_AUTHORIZATION=f"Bearer {r.json()['access']}")
        return c

    def libro(self, total=300):
        r = self.c.post("/api/contenidos/", {"categoria": "libro", "titulo": "Cien años de soledad", "total_paginas": total}, format="json")
        self.assertEqual(r.status_code, 201)
        return r.json()

    def test_salud(self):
        self.assertEqual(APIClient().get("/api/").json()["estado"], "ok")

    def test_sin_token_responde_401(self):
        self.assertEqual(APIClient().get("/api/contenidos/").status_code, 401)
        c = APIClient()
        c.credentials(HTTP_AUTHORIZATION="Bearer token-falso")
        self.assertEqual(c.get("/api/contenidos/").status_code, 401)

    def test_registro_de_contenido_valida_los_obligatorios(self):
        r = self.c.post("/api/contenidos/", {"categoria": "libro", "titulo": ""}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("titulo", r.json())
        r = self.c.post("/api/contenidos/", {"categoria": "pelicula", "titulo": "Coco"}, format="json")
        self.assertIn("duracion_minutos", r.json())
        r = self.c.post("/api/contenidos/", {"categoria": "serie", "titulo": "Dark"}, format="json")
        self.assertIn("categoria", r.json())

    def test_respuesta_del_progreso_como_en_el_manual(self):
        libro = self.libro()
        self.assertEqual((libro["estado"], libro["progreso"]["porcentaje"]), ("pendiente", 0))
        r = self.c.put(f"/api/contenidos/{libro['id']}/progreso/", {"valor": 120}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["estado"], "en_progreso")
        self.assertEqual(r.json()["progreso"]["valor_actual"], 120)
        self.assertEqual(r.json()["progreso"]["porcentaje"], 40)
        r = self.c.put(f"/api/contenidos/{libro['id']}/progreso/", {"valor": 300}, format="json")
        self.assertEqual(r.json()["estado"], "terminado")
        r = self.c.put(f"/api/contenidos/{libro['id']}/progreso/", {"valor": 301}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("valor", r.json())

    def test_valoracion(self):
        libro = self.libro()
        r = self.c.put(f"/api/contenidos/{libro['id']}/valoracion/", {"calificacion": 6}, format="json")
        self.assertEqual(r.json(), {"calificacion": ["La calificación debe estar entre 1 y 5."]})
        r = self.c.put(f"/api/contenidos/{libro['id']}/valoracion/", {"calificacion": 5, "resena": "Excelente"}, format="json")
        self.assertEqual(r.json()["valoracion"]["calificacion"], 5)
        self.assertEqual(self.c.delete(f"/api/contenidos/{libro['id']}/valoracion/").status_code, 204)
        self.assertIsNone(self.c.get(f"/api/contenidos/{libro['id']}/").json()["valoracion"])

    def test_filtros_edicion_estado_y_eliminacion(self):
        libro = self.libro()
        self.c.post("/api/contenidos/", {"categoria": "videojuego", "titulo": "Minecraft", "plataforma": "PC"}, format="json")
        self.assertEqual(len(self.c.get("/api/contenidos/?categoria=videojuego").json()), 1)
        self.assertEqual(len(self.c.get("/api/contenidos/?q=CIEN").json()), 1)
        self.assertEqual(len(self.c.get("/api/contenidos/?q=(").json()), 0)
        r = self.c.put(f"/api/contenidos/{libro['id']}/", {"titulo": "Rayuela", "total_paginas": 600, "categoria": "pelicula"}, format="json")
        self.assertEqual((r.json()["titulo"], r.json()["categoria"], r.json()["total_paginas"]), ("Rayuela", "libro", 600))
        r = self.c.patch(f"/api/contenidos/{libro['id']}/estado/", {"estado": "terminado"}, format="json")
        self.assertEqual(r.json()["estado"], "terminado")
        self.assertEqual(self.c.patch(f"/api/contenidos/{libro['id']}/estado/", {"estado": "otro"}, format="json").status_code, 400)
        self.assertEqual(len(self.c.get("/api/contenidos/?estado=terminado").json()), 1)
        self.assertEqual(self.c.delete(f"/api/contenidos/{libro['id']}/").status_code, 204)
        self.assertEqual(self.c.get(f"/api/contenidos/{libro['id']}/").status_code, 404)
        self.assertEqual(self.c.get("/api/contenidos/no-es-un-id/").status_code, 404)

    def test_un_usuario_no_ve_ni_modifica_lo_de_otro(self):
        libro = self.libro()
        otro = self.cliente("beto@correo.com")
        self.assertEqual(otro.get(f"/api/contenidos/{libro['id']}/").status_code, 404)
        self.assertEqual(otro.put(f"/api/contenidos/{libro['id']}/progreso/", {"valor": 10}, format="json").status_code, 404)
        self.assertEqual(otro.delete(f"/api/contenidos/{libro['id']}/").status_code, 404)
        self.assertEqual(otro.get("/api/contenidos/").json(), [])
