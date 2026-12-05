"""Patrón Strategy: cada categoría mide el avance de una forma distinta.

Progreso delega el cálculo del porcentaje en una EstrategiaProgreso; agregar una
categoría nueva solo exige una estrategia nueva, sin modificar la clase Progreso.
"""
from abc import ABC, abstractmethod


class EstrategiaProgreso(ABC):
    """Interfaz común de las estrategias de cálculo del avance."""

    @abstractmethod
    def tope(self):
        """Valor que equivale al 100 %."""

    def calcular(self, valor):
        tope = self.tope()
        if not tope:
            return 0
        return max(0, min(100, round(float(valor) / tope * 100)))


class PorPaginas(EstrategiaProgreso):
    def __init__(self, total_paginas):
        self.total_paginas = int(total_paginas)

    def tope(self):
        return self.total_paginas


class PorMinutos(EstrategiaProgreso):
    def __init__(self, duracion_minutos):
        self.duracion_minutos = int(duracion_minutos)

    def tope(self):
        return self.duracion_minutos


class PorPorcentaje(EstrategiaProgreso):
    def tope(self):
        return 100
