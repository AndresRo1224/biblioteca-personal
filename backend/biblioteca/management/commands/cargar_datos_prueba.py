"""Carga de datos para verificar el RNF-07: 50 usuarios con 500 registros cada uno.

Úsalo en una base de datos aparte, por ejemplo con MONGODB_DB_NAME=biblioteca_carga.
"""
import random
from datetime import timedelta

from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand

from biblioteca.dominio.modelo import ahora, crear_contenido
from persistencia.conexion import ConexionMongoDB
from persistencia.mapeo import contenido_a_documento


class Command(BaseCommand):
    help = "Crea usuarios y contenidos de prueba para medir el rendimiento y el espacio usado"

    def add_arguments(self, parser):
        parser.add_argument("--usuarios", type=int, default=50)
        parser.add_argument("--registros", type=int, default=500)

    def handle(self, *args, usuarios, registros, **opciones):
        db = ConexionMongoDB.obtener()
        clave = make_password("prueba1234")
        base = ahora()
        total = 0
        for n in range(usuarios):
            correo = f"carga{n:03d}@prueba.com"
            if db.usuarios.find_one({"correo": correo}):
                continue
            uid = str(db.usuarios.insert_one({"nombre": f"Usuario {n:03d}", "correo": correo, "contrasena_hash": clave,
                                              "fecha_registro": base, "version_esquema": 1}).inserted_id)
            docs = []
            for i in range(registros):
                cat = random.choice(["libro", "pelicula", "videojuego"])
                propios = {"libro": {"total_paginas": random.randint(80, 900)}, "pelicula": {"duracion_minutos": random.randint(70, 200)},
                           "videojuego": {"plataforma": random.choice(["PC", "PlayStation", "Xbox", "Switch"])}}[cat]
                c = crear_contenido(cat, usuario_id=uid, titulo=f"Título de prueba {i:03d}", creador="Autor de prueba",
                                    anio=random.randint(1950, 2026), genero="Prueba", fecha_creacion=base - timedelta(minutes=i), **propios)
                c.registrar_avance(random.randint(0, c.progreso.estrategia.tope()))
                if random.random() < 0.5:
                    c.valorar(random.randint(1, 5), "Reseña de prueba")
                docs.append(contenido_a_documento(c))
            db.contenidos.insert_many(docs)
            total += len(docs)
        self.stdout.write(self.style.SUCCESS(f"{total} contenidos creados."))
        try:
            tam = db.command("dbstats").get("dataSize", 0) / 1024 / 1024
            self.stdout.write(f"Tamaño de los datos: {tam:.1f} MB de 512 MB.")
        except Exception:
            pass
