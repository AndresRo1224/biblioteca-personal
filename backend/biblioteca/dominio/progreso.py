"""Patrones Strategy y Factory Method: cada categoría calcula su avance a su manera."""
from abc import ABC, abstractmethod


class EstrategiaProgreso(ABC):
    def __init__(self, total=100):
        self.total = total

    def tope(self):
        return self.total

    def porcentaje(self, valor):
        if not self.tope():
            return 0
        return max(0, min(100, round(float(valor) / self.tope() * 100)))

    @abstractmethod
    def unidad(self):
        ...


class PorPaginas(EstrategiaProgreso):
    def unidad(self):
        return "páginas"


class PorMinutos(EstrategiaProgreso):
    def unidad(self):
        return "minutos"


class PorPorcentaje(EstrategiaProgreso):
    def __init__(self, total=100):
        super().__init__(100)

    def unidad(self):
        return "porcentaje"


def crear_estrategia(contenido):
    """Factory Method: la categoría decide qué estrategia se usa."""
    categoria = contenido["categoria"]
    if categoria == "libro":
        return PorPaginas(contenido.get("total") or 0)
    if categoria == "pelicula":
        return PorMinutos(contenido.get("total") or 0)
    if categoria == "videojuego":
        return PorPorcentaje()
    raise ValueError(f"Categoría desconocida: {categoria}")


def estado_segun_avance(porcentaje, valor):
    """El primer avance pasa el contenido a en progreso; el 100 % lo deja terminado."""
    if porcentaje >= 100:
        return "terminado"
    if float(valor) > 0:
        return "en_progreso"
    return "pendiente"
