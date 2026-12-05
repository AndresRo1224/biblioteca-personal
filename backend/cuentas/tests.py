from django.test import SimpleTestCase
from rest_framework.test import APIClient

from persistencia.conexion import ConexionMongoDB


class CuentasTests(SimpleTestCase):
    def setUp(self):
        ConexionMongoDB.reiniciar()
        self.c = APIClient()
        self.c.post("/api/auth/registro/", {"nombre": "Ana", "correo": "ana@correo.com", "contrasena": "secreta123"}, format="json")

    def test_registro_rechaza_correo_repetido_y_contrasena_corta(self):
        r = self.c.post("/api/auth/registro/", {"nombre": "Ana", "correo": "ANA@correo.com", "contrasena": "secreta123"}, format="json")
        self.assertEqual(r.json(), {"correo": ["Este correo ya está registrado."]})
        r = self.c.post("/api/auth/registro/", {"nombre": "Beto", "correo": "beto@correo.com", "contrasena": "corta"}, format="json")
        self.assertEqual(r.json(), {"contrasena": ["La contraseña debe tener al menos 8 caracteres."]})

    def test_la_contrasena_se_guarda_con_pbkdf2(self):
        doc = ConexionMongoDB.obtener().usuarios.find_one({"correo": "ana@correo.com"})
        self.assertTrue(doc["contrasena_hash"].startswith("pbkdf2_sha256$"))
        self.assertNotIn("secreta123", str(doc))

    def test_login_y_renovacion_del_token(self):
        r = self.c.post("/api/auth/login/", {"correo": "ana@correo.com", "contrasena": "mala-clave"}, format="json")
        self.assertEqual((r.status_code, r.json()["detail"]), (400, "Correo o contraseña incorrectos."))
        r = self.c.post("/api/auth/login/", {"correo": "ana@correo.com", "contrasena": "secreta123"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(set(r.json()), {"access", "refresh", "usuario"})
        nuevo = self.c.post("/api/auth/token/refresh/", {"refresh": r.json()["refresh"]}, format="json")
        self.assertEqual(nuevo.status_code, 200)
        self.assertEqual(self.c.post("/api/auth/token/refresh/", {"refresh": "malo"}, format="json").status_code, 401)
        self.assertEqual(self.c.post("/api/auth/token/refresh/", {"refresh": r.json()["access"]}, format="json").status_code, 401)
