"""Cuenta de prueba con contenidos de ejemplo."""
from datetime import timedelta

from biblioteca.dominio.modelo import Usuario, ahora, crear_contenido

from .repositorios import RepositorioContenidos, RepositorioUsuarios

DEMO = {"nombre": "Laura Martínez", "correo": "laura.martinez@correo.com", "contrasena": "biblioteca123"}

EJEMPLOS = [
    ("libro", "Cien años de soledad", "Gabriel García Márquez", 1967, "Novela", {"total_paginas": 300}, 120, None),
    ("pelicula", "Interestelar", "Christopher Nolan", 2014, "Ciencia ficción", {"duracion_minutos": 169}, 169,
     (5, "La banda sonora y la escena del muelle son lo mejor.")),
    ("videojuego", "Minecraft", "Mojang Studios", 2011, "Mundo abierto", {"plataforma": "PC"}, 60, (4, "")),
    ("libro", "El principito", "Antoine de Saint-Exupéry", 1943, "Fábula", {"total_paginas": 96}, 96,
     (5, "Corto, pero para releer cada cierto tiempo.")),
    ("pelicula", "Coco", "Lee Unkrich", 2017, "Animación", {"duracion_minutos": 105}, 0, None),
    ("videojuego", "Hollow Knight", "Team Cherry", 2017, "Metroidvania", {"plataforma": "Nintendo Switch"}, 0, None),
    ("libro", "Rayuela", "Julio Cortázar", 1963, "Novela", {"total_paginas": 600}, 45, None),
    ("pelicula", "El viaje de Chihiro", "Hayao Miyazaki", 2001, "Animación", {"duracion_minutos": 125}, 125, (4, "")),
]


def sembrar():
    """Crea la cuenta de prueba si no existe. Devuelve cuántos contenidos creó."""
    usuarios = RepositorioUsuarios()
    if usuarios.buscar_por_correo(DEMO["correo"]):
        return 0
    u = usuarios.crear(Usuario.nuevo(DEMO["nombre"], DEMO["correo"], DEMO["contrasena"]))
    repo = RepositorioContenidos()
    base = ahora()
    for i, (cat, titulo, creador, anio, genero, propios, avance, valoracion) in enumerate(EJEMPLOS):
        fecha = base - timedelta(hours=i)
        c = crear_contenido(cat, usuario_id=u.id, titulo=titulo, creador=creador, anio=anio, genero=genero,
                            fecha_creacion=fecha, **propios)
        if avance:
            c.registrar_avance(avance)
        if valoracion:
            c.valorar(*valoracion)
        c.fecha_actualizacion = fecha
        repo.crear(c)
    return len(EJEMPLOS)
