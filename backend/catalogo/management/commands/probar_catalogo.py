"""Consulta cada catálogo externo con un título conocido y muestra lo que devuelve."""
import time

from django.core.management.base import BaseCommand

from catalogo.fuentes import FUENTES

EJEMPLOS = {"libro": "cien años de soledad", "pelicula": "interestelar", "videojuego": "minecraft"}


class Command(BaseCommand):
    help = "Verifica la conexión con los catálogos de libros, películas y videojuegos"

    @staticmethod
    def fuentes(categoria):
        """Cada catálogo por separado, también los que se consultan en carrera."""
        for f in FUENTES[categoria]:
            yield from ([f.principal, f.respaldo] if hasattr(f, "principal") else [f])

    def handle(self, *args, **opciones):
        for categoria, texto in EJEMPLOS.items():
            for fuente in self.fuentes(categoria):
                inicio = time.monotonic()
                try:
                    r = fuente.buscar(texto, 6)
                except Exception as e:
                    self.stdout.write(f"[catálogo] {categoria} · {fuente.nombre}: ERROR {e}")
                    continue
                ms = (time.monotonic() - inicio) * 1000
                primero = r[0] if r else {}
                self.stdout.write(f"[catálogo] {categoria} · {fuente.nombre}: {len(r)} resultados en {ms:.0f} ms · {primero}")

