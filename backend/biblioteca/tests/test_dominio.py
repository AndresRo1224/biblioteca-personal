from django.test import SimpleTestCase

from biblioteca.dominio.modelo import ErrorDominio, Estado, Libro, Pelicula, Valoracion, Videojuego, crear_contenido
from biblioteca.dominio.progreso import PorMinutos, PorPaginas, PorPorcentaje


class EstrategiasTests(SimpleTestCase):
    def test_factory_method_cada_categoria_crea_su_estrategia(self):
        self.assertIsInstance(Libro("Rayuela", total_paginas=600).crear_estrategia(), PorPaginas)
        self.assertIsInstance(Pelicula("Coco", duracion_minutos=105).crear_estrategia(), PorMinutos)
        self.assertIsInstance(Videojuego("Minecraft").crear_estrategia(), PorPorcentaje)

    def test_strategy_calcula_el_porcentaje(self):
        self.assertEqual(PorPaginas(300).calcular(120), 40)
        self.assertEqual(PorMinutos(90).calcular(45), 50)
        self.assertEqual(PorPorcentaje().calcular(60), 60)
        self.assertEqual(PorPaginas(100).calcular(150), 100)


class ContenidoTests(SimpleTestCase):
    def test_contenido_nuevo_inicia_pendiente_con_cero(self):
        c = crear_contenido("libro", titulo="Rayuela", total_paginas=600)
        self.assertEqual((c.estado, c.progreso.porcentaje), (Estado.PENDIENTE, 0))

    def test_reglas_de_estado_al_registrar_avance(self):
        c = Libro("Cien años de soledad", total_paginas=300)
        self.assertEqual(c.registrar_avance(120), 40)
        self.assertEqual(c.estado, Estado.EN_PROGRESO)
        c.registrar_avance(300)
        self.assertEqual(c.estado, Estado.TERMINADO)

    def test_avance_fuera_de_rango(self):
        with self.assertRaises(ErrorDominio):
            Libro("Rayuela", total_paginas=600).registrar_avance(601)

    def test_cambio_manual_de_estado(self):
        c = Libro("El principito", total_paginas=96)
        c.registrar_avance(96)
        c.cambiar_estado("en_progreso")
        self.assertEqual(c.estado, Estado.EN_PROGRESO)

    def test_editar_el_total_recalcula_el_porcentaje(self):
        c = Libro("Rayuela", total_paginas=600)
        c.registrar_avance(300)
        c.actualizar_datos(titulo="Rayuela", total_paginas=300)
        self.assertEqual((c.progreso.porcentaje, c.estado), (100, Estado.TERMINADO))

    def test_valoracion_valida_los_limites(self):
        self.assertTrue(Valoracion(5, "Excelente").validar())
        for mala in (Valoracion(0), Valoracion(6), Valoracion(3, "x" * 501)):
            with self.assertRaises(ErrorDominio):
                mala.validar()

    def test_categoria_desconocida(self):
        with self.assertRaises(ErrorDominio):
            crear_contenido("serie", titulo="Dark")
