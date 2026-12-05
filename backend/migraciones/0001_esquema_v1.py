"""Versión 1 del esquema: el progreso y la valoración pasan a ser subdocumentos del contenido,
el total se guarda con el nombre propio de cada categoría y se agregan fechas y version_esquema."""
from datetime import datetime, timezone

CAMPO_TOTAL = {"libro": "total_paginas", "pelicula": "duracion_minutos"}


def aplicar(db):
    ahora = datetime.now(timezone.utc)
    modificados = 0
    for d in db.contenidos.find({"version_esquema": {"$exists": False}}):
        valor = d.get("valor", 0)
        calificacion = d.get("calificacion", 0)
        creado = d.get("creado")
        cambios = {
            "progreso": {"valor_actual": valor, "porcentaje": d.get("porcentaje", 0)},
            "valoracion": {"calificacion": calificacion, "resena": d.get("resena", ""), "fecha": ahora} if calificacion else None,
            "fecha_creacion": datetime.fromtimestamp(creado / 1000, timezone.utc) if creado else ahora,
            "fecha_actualizacion": ahora,
            "version_esquema": 1,
        }
        if d["categoria"] in CAMPO_TOTAL:
            cambios[CAMPO_TOTAL[d["categoria"]]] = d.get("total")
        quitar = {k: "" for k in ("valor", "porcentaje", "calificacion", "resena", "creado", "total") if k in d}
        operacion = {"$set": cambios}
        if quitar:
            operacion["$unset"] = quitar
        db.contenidos.update_one({"_id": d["_id"]}, operacion)
        modificados += 1
    for u in db.usuarios.find({"version_esquema": {"$exists": False}}):
        cambios = {"version_esquema": 1, "fecha_registro": u.get("fecha_registro", ahora)}
        operacion = {"$set": cambios}
        if "contrasena" in u:
            cambios["contrasena_hash"] = u["contrasena"]
            operacion["$unset"] = {"contrasena": ""}
        db.usuarios.update_one({"_id": u["_id"]}, operacion)
        modificados += 1
    return modificados
