from django.test import SimpleTestCase

from biblioteca.dominio.progreso import PorMinutos, PorPaginas, PorPorcentaje, crear_estrategia, estado_segun_avance


class ProgresoTests(SimpleTestCase):
    def test_factory_crea_la_estrategia_de_cada_categoria(self):
        self.assertIsInstance(crear_estrategia({"categoria": "libro", "total": 300}), PorPaginas)
        self.assertIsInstance(crear_estrategia({"categoria": "pelicula", "total": 90}), PorMinutos)
        self.assertIsInstance(crear_estrategia({"categoria": "videojuego"}), PorPorcentaje)

    def test_porcentajes(self):
        self.assertEqual(PorPaginas(300).porcentaje(120), 40)
        self.assertEqual(PorMinutos(90).porcentaje(45), 50)
        self.assertEqual(PorPorcentaje().porcentaje(60), 60)

    def test_reglas_de_estado(self):
        self.assertEqual(estado_segun_avance(0, 0), "pendiente")
        self.assertEqual(estado_segun_avance(10, 30), "en_progreso")
        self.assertEqual(estado_segun_avance(100, 300), "terminado")
