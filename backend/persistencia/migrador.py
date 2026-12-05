"""Migración de datos entre versiones (apartado 9.3 del manual técnico).

Cada cambio de estructura es un script numerado en backend/migraciones/ con una función
aplicar(db) que devuelve cuántos documentos modificó. Los scripts aplicados se registran en
la colección migraciones_aplicadas, así cada uno se ejecuta una sola vez.
"""
import importlib.util
import re
from datetime import datetime, timezone

from django.conf import settings

from .conexion import ConexionMongoDB

CARPETA = settings.BASE_DIR / "migraciones"
PATRON = re.compile(r"^\d{4}_[a-z0-9_]+\.py$")


def pendientes(db):
    hechas = {m["nombre"] for m in db.migraciones_aplicadas.find({}, {"nombre": 1})}
    return [p for p in sorted(CARPETA.iterdir()) if PATRON.match(p.name) and p.stem not in hechas]


def migrar(salida=print):
    db = ConexionMongoDB.obtener()
    aplicadas = []
    for ruta in pendientes(db):
        spec = importlib.util.spec_from_file_location(f"migraciones.{ruta.stem}", ruta)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        modificados = modulo.aplicar(db)
        db.migraciones_aplicadas.insert_one({"nombre": ruta.stem, "documentos": modificados,
                                             "fecha": datetime.now(timezone.utc)})
        salida(f"{ruta.stem}: {modificados} documentos migrados")
        aplicadas.append(ruta.stem)
    if not aplicadas:
        salida("No hay migraciones pendientes.")
    return aplicadas
