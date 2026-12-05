"""Cuenta de prueba con contenidos de ejemplo para la demostración."""
import time

from django.contrib.auth.hashers import make_password

from ..dominio.progreso import crear_estrategia, estado_segun_avance

DEMO = {"nombre": "Laura Martínez", "correo": "laura.martinez@correo.com", "contrasena": "biblioteca123"}
SEED = [
    ("libro", "Cien años de soledad", "Gabriel García Márquez", 1967, "Novela", 300, 120, 0, ""),
    ("pelicula", "Interestelar", "Christopher Nolan", 2014, "Ciencia ficción", 169, 169, 5, "La banda sonora y la escena del muelle son lo mejor."),
    ("videojuego", "Minecraft", "Mojang Studios", 2011, "Mundo abierto", 100, 60, 4, ""),
    ("libro", "El principito", "Antoine de Saint-Exupéry", 1943, "Fábula", 96, 96, 5, "Corto, pero para releer cada cierto tiempo."),
    ("pelicula", "Coco", "Lee Unkrich", 2017, "Animación", 105, 0, 0, ""),
    ("videojuego", "Hollow Knight", "Team Cherry", 2017, "Metroidvania", 100, 0, 0, ""),
    ("libro", "Rayuela", "Julio Cortázar", 1963, "Novela", 600, 45, 0, ""),
    ("pelicula", "El viaje de Chihiro", "Hayao Miyazaki", 2001, "Animación", 125, 125, 4, ""),
]



def sembrar(db):
    """Crea la cuenta de prueba si no existe. Devuelve cuántos contenidos creó."""
    if db.usuarios.find_one({"correo": DEMO["correo"]}):
        return 0
    uid = str(db.usuarios.insert_one({"nombre": DEMO["nombre"], "correo": DEMO["correo"], "contrasena": make_password(DEMO["contrasena"])}).inserted_id)
    ahora = int(time.time() * 1000)
    docs = []
    for i, (cat, titulo, creador, anio, genero, total, valor, cal, resena) in enumerate(SEED):
        d = {"usuario_id": uid, "categoria": cat, "titulo": titulo, "creador": creador, "anio": anio, "genero": genero,
             "plataforma": {"Minecraft": "PC", "Hollow Knight": "Nintendo Switch"}.get(titulo, ""), "total": total,
             "valor": valor, "calificacion": cal, "resena": resena, "creado": ahora - i * 3_600_000}
        d["porcentaje"] = crear_estrategia(d).porcentaje(valor)
        d["estado"] = estado_segun_avance(d["porcentaje"], valor)
        docs.append(d)
    db.contenidos.insert_many(docs)
    return len(docs)
