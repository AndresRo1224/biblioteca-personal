"""Modelo de dominio (Figura 3 del documento de diseño).

Contenido es abstracta y sus subclases son las categorías. Cada subclase redefine
crear_estrategia() (patrón Factory Method) y Progreso usa esa estrategia (patrón Strategy).
Progreso y Valoración forman parte del contenido y se guardan incrustados en su documento.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

from django.contrib.auth.hashers import check_password, make_password

from .progreso import PorMinutos, PorPaginas, PorPorcentaje


def ahora():
    return datetime.now(timezone.utc)


class ErrorDominio(ValueError):
    """Una regla del dominio no se cumple; la API responde 400 con el motivo."""

    def __init__(self, campo, mensaje):
        super().__init__(mensaje)
        self.campo = campo
        self.mensaje = mensaje


class Estado(str, Enum):
    PENDIENTE = "pendiente"
    EN_PROGRESO = "en_progreso"
    TERMINADO = "terminado"


@dataclass
class Usuario:
    nombre: str
    correo: str
    contrasena_hash: str
    fecha_registro: datetime = field(default_factory=ahora)
    id: str | None = None

    @classmethod
    def nuevo(cls, nombre, correo, clave):
        return cls(nombre=nombre.strip(), correo=correo.strip().lower(), contrasena_hash=make_password(clave))

    def verificar_clave(self, clave):
        return check_password(clave, self.contrasena_hash)


@dataclass
class Valoracion:
    calificacion: int
    resena: str = ""
    fecha: datetime = field(default_factory=ahora)

    def validar(self):
        c = self.calificacion
        if isinstance(c, bool) or not isinstance(c, int) or not 1 <= c <= 5:
            raise ErrorDominio("calificacion", "La calificación debe estar entre 1 y 5.")
        if len(self.resena or "") > 500:
            raise ErrorDominio("resena", "La reseña no puede superar los 500 caracteres.")
        return True


class Progreso:
    def __init__(self, estrategia, valor_actual=0):
        self.estrategia = estrategia
        self.valor_actual = min(max(0, valor_actual), estrategia.tope())
        self.porcentaje = estrategia.calcular(self.valor_actual)

    def actualizar(self, valor):
        tope = self.estrategia.tope()
        if valor < 0 or valor > tope:
            raise ErrorDominio("valor", f"El valor debe estar entre 0 y {tope}.")
        self.valor_actual = valor
        self.porcentaje = self.estrategia.calcular(valor)
        return self.porcentaje


class Contenido(ABC):
    categoria = None

    def __init__(self, titulo, creador="", anio=None, genero="", estado=Estado.PENDIENTE, valor_actual=0,
                 valoracion=None, id=None, usuario_id=None, fecha_creacion=None, fecha_actualizacion=None):
        self.id = id
        self.usuario_id = usuario_id
        self.titulo = titulo.strip()
        self.creador = (creador or "").strip()
        self.anio = anio
        self.genero = (genero or "").strip()
        self.estado = Estado(estado)
        self.valoracion = valoracion
        self.fecha_creacion = fecha_creacion or ahora()
        self.fecha_actualizacion = fecha_actualizacion or self.fecha_creacion
        self.progreso = Progreso(self.crear_estrategia(), valor_actual)

    @abstractmethod
    def crear_estrategia(self):
        """Factory Method: cada categoría crea su forma de calcular el avance."""

    @abstractmethod
    def datos_categoria(self):
        """Dato propio de la categoría (páginas, duración o plataforma)."""

    def _tocar(self):
        self.fecha_actualizacion = ahora()

    def cambiar_estado(self, nuevo):
        self.estado = Estado(nuevo)
        self._tocar()

    def registrar_avance(self, valor):
        porcentaje = self.progreso.actualizar(valor)
        if porcentaje >= 100:
            self.cambiar_estado(Estado.TERMINADO)
        elif valor > 0:
            self.cambiar_estado(Estado.EN_PROGRESO)
        else:
            self.cambiar_estado(Estado.PENDIENTE)
        return porcentaje

    def valorar(self, calificacion, resena=""):
        valoracion = Valoracion(calificacion, (resena or "").strip())
        valoracion.validar()
        self.valoracion = valoracion
        self._tocar()

    def eliminar_valoracion(self):
        self.valoracion = None
        self._tocar()

    def actualizar_datos(self, titulo, creador="", anio=None, genero="", **propios):
        self.titulo, self.creador, self.anio, self.genero = titulo.strip(), (creador or "").strip(), anio, (genero or "").strip()
        self._actualizar_propios(**propios)
        # Si cambia el total, el avance se ajusta al nuevo tope y se recalcula el porcentaje.
        valor = self.progreso.valor_actual
        self.progreso = Progreso(self.crear_estrategia(), valor)
        if self.progreso.valor_actual > 0:
            self.registrar_avance(self.progreso.valor_actual)
        self._tocar()

    def _actualizar_propios(self, **propios):
        pass


class Libro(Contenido):
    categoria = "libro"

    def __init__(self, *args, total_paginas, **kwargs):
        self.total_paginas = int(total_paginas)
        super().__init__(*args, **kwargs)

    def crear_estrategia(self):
        return PorPaginas(self.total_paginas)

    def datos_categoria(self):
        return {"total_paginas": self.total_paginas}

    def _actualizar_propios(self, total_paginas=None, **_):
        if total_paginas:
            self.total_paginas = int(total_paginas)


class Pelicula(Contenido):
    categoria = "pelicula"

    def __init__(self, *args, duracion_minutos, **kwargs):
        self.duracion_minutos = int(duracion_minutos)
        super().__init__(*args, **kwargs)

    def crear_estrategia(self):
        return PorMinutos(self.duracion_minutos)

    def datos_categoria(self):
        return {"duracion_minutos": self.duracion_minutos}

    def _actualizar_propios(self, duracion_minutos=None, **_):
        if duracion_minutos:
            self.duracion_minutos = int(duracion_minutos)


class Videojuego(Contenido):
    categoria = "videojuego"

    def __init__(self, *args, plataforma="", **kwargs):
        self.plataforma = (plataforma or "").strip()
        super().__init__(*args, **kwargs)

    def crear_estrategia(self):
        return PorPorcentaje()

    def datos_categoria(self):
        return {"plataforma": self.plataforma}

    def _actualizar_propios(self, plataforma=None, **_):
        if plataforma is not None:
            self.plataforma = plataforma.strip()


CATEGORIAS = {"libro": Libro, "pelicula": Pelicula, "videojuego": Videojuego}


def crear_contenido(categoria, **datos):
    """Crea la subclase de Contenido que corresponde a la categoría."""
    try:
        clase = CATEGORIAS[categoria]
    except KeyError:
        raise ErrorDominio("categoria", "Elige una categoría.")
    return clase(**datos)
