from django.test import SimpleTestCase

from persistencia.conexion import ConexionMongoDB
from persistencia.mapeo import documento_a_contenido
from persistencia.migrador import migrar
from persistencia.semilla import DEMO, sembrar


class PersistenciaTests(SimpleTestCase):
    def setUp(self):
        ConexionMongoDB.reiniciar()

    def test_singleton_reutiliza_la_misma_conexion(self):
        self.assertIs(ConexionMongoDB.obtener(), ConexionMongoDB.obtener())

    def test_migracion_convierte_el_esquema_anterior(self):
        db = ConexionMongoDB.obtener()
        db.usuarios.insert_one({"nombre": "Ana", "correo": "ana@correo.com", "contrasena": "hash"})
        db.contenidos.insert_one({"usuario_id": "u1", "categoria": "libro", "titulo": "Rayuela", "total": 600, "valor": 300,
                                  "porcentaje": 50, "estado": "en_progreso", "calificacion": 4, "resena": "Buena", "creado": 1_700_000_000_000})
        self.assertEqual(migrar(lambda *_: None), ["0001_esquema_v1"])
        d = db.contenidos.find_one({})
        self.assertEqual((d["total_paginas"], d["progreso"], d["version_esquema"]), (600, {"valor_actual": 300, "porcentaje": 50}, 1))
        self.assertNotIn("total", d)
        self.assertEqual(documento_a_contenido(d).valoracion.calificacion, 4)
        self.assertIn("contrasena_hash", db.usuarios.find_one({}))
        self.assertEqual(migrar(lambda *_: None), [])

    def test_semilla_crea_la_cuenta_de_prueba_una_sola_vez(self):
        self.assertEqual(sembrar(), 8)
        self.assertEqual(sembrar(), 0)
        db = ConexionMongoDB.obtener()
        self.assertTrue(db.usuarios.find_one({"correo": DEMO["correo"]}))
        self.assertEqual(db.contenidos.count_documents({}), 8)
