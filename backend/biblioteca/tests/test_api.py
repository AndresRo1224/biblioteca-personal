from django.test import SimpleTestCase, override_settings
from rest_framework.test import APIClient

from biblioteca.persistencia.conexion import ConexionMongoDB


@override_settings(USAR_MONGOMOCK=True)
class ApiTests(SimpleTestCase):
    def setUp(self):
        ConexionMongoDB.reiniciar()
        self.c = APIClient()
        r = self.c.post("/api/auth/registro/", {"nombre": "Ana", "correo": "ana@correo.com", "contrasena": "secreta123"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.tokens = r.json()
        self.c.credentials(HTTP_AUTHORIZATION=f"Bearer {self.tokens['access']}")

    def crear_libro(self, total=300):
        r = self.c.post("/api/contenidos/", {"categoria": "libro", "titulo": "Cien años de soledad", "total": total}, format="json")
        self.assertEqual(r.status_code, 201)
        return r.json()

    def test_registro_valida_correo_repetido_y_contrasena_corta(self):
        c = APIClient()
        r = c.post("/api/auth/registro/", {"nombre": "Ana", "correo": "ana@correo.com", "contrasena": "secreta123"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("correo", r.json())
        r = c.post("/api/auth/registro/", {"nombre": "Beto", "correo": "beto@correo.com", "contrasena": "corta"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("contrasena", r.json())

    def test_login_y_renovacion_del_token(self):
        c = APIClient()
        self.assertEqual(c.post("/api/auth/login/", {"correo": "ana@correo.com", "contrasena": "mala"}, format="json").status_code, 400)
        r = c.post("/api/auth/login/", {"correo": "ana@correo.com", "contrasena": "secreta123"}, format="json")
        self.assertEqual(r.status_code, 200)
        r = c.post("/api/auth/token/refresh/", {"refresh": r.json()["refresh"]}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.json())

    def test_sin_token_responde_401(self):
        self.assertEqual(APIClient().get("/api/contenidos/").status_code, 401)

    def test_contenido_nuevo_queda_pendiente_y_el_avance_actualiza_el_estado(self):
        libro = self.crear_libro()
        self.assertEqual((libro["estado"], libro["porcentaje"]), ("pendiente", 0))
        r = self.c.put(f"/api/contenidos/{libro['id']}/progreso/", {"valor": 120}, format="json")
        self.assertEqual((r.json()["estado"], r.json()["porcentaje"]), ("en_progreso", 40))
        r = self.c.put(f"/api/contenidos/{libro['id']}/progreso/", {"valor": 300}, format="json")
        self.assertEqual(r.json()["estado"], "terminado")
        self.assertEqual(self.c.put(f"/api/contenidos/{libro['id']}/progreso/", {"valor": 301}, format="json").status_code, 400)

    def test_valoracion_valida_el_rango(self):
        libro = self.crear_libro()
        self.assertEqual(self.c.put(f"/api/contenidos/{libro['id']}/valoracion/", {"calificacion": 6}, format="json").status_code, 400)
        r = self.c.put(f"/api/contenidos/{libro['id']}/valoracion/", {"calificacion": 5, "resena": "Excelente"}, format="json")
        self.assertEqual(r.json()["calificacion"], 5)
        self.assertEqual(self.c.delete(f"/api/contenidos/{libro['id']}/valoracion/").status_code, 204)

    def test_filtros_edicion_y_eliminacion(self):
        libro = self.crear_libro()
        self.c.post("/api/contenidos/", {"categoria": "videojuego", "titulo": "Minecraft"}, format="json")
        self.assertEqual(len(self.c.get("/api/contenidos/?categoria=videojuego").json()), 1)
        self.assertEqual(len(self.c.get("/api/contenidos/?q=cien").json()), 1)
        r = self.c.put(f"/api/contenidos/{libro['id']}/", {"titulo": "Rayuela", "total": 600}, format="json")
        self.assertEqual(r.json()["titulo"], "Rayuela")
        self.assertEqual(self.c.patch(f"/api/contenidos/{libro['id']}/estado/", {"estado": "terminado"}, format="json").json()["estado"], "terminado")
        self.assertEqual(self.c.delete(f"/api/contenidos/{libro['id']}/").status_code, 204)
        self.assertEqual(self.c.get(f"/api/contenidos/{libro['id']}/").status_code, 404)

    def test_un_usuario_no_ve_los_contenidos_de_otro(self):
        libro = self.crear_libro()
        otro = APIClient()
        t = otro.post("/api/auth/registro/", {"nombre": "Beto", "correo": "beto@correo.com", "contrasena": "secreta123"}, format="json").json()
        otro.credentials(HTTP_AUTHORIZATION=f"Bearer {t['access']}")
        self.assertEqual(otro.get(f"/api/contenidos/{libro['id']}/").status_code, 404)
        self.assertEqual(otro.get("/api/contenidos/").json(), [])
