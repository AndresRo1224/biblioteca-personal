"""Conversión entre los objetos del dominio y los documentos de MongoDB (versión de esquema 1)."""
from biblioteca.dominio.modelo import Estado, Usuario, Valoracion, crear_contenido

VERSION_ESQUEMA = 1


def usuario_a_documento(u):
    return {"nombre": u.nombre, "correo": u.correo, "contrasena_hash": u.contrasena_hash,
            "fecha_registro": u.fecha_registro, "version_esquema": VERSION_ESQUEMA}


def documento_a_usuario(d):
    return Usuario(id=str(d["_id"]), nombre=d["nombre"], correo=d["correo"],
                   contrasena_hash=d["contrasena_hash"], fecha_registro=d.get("fecha_registro"))


def contenido_a_documento(c):
    v = c.valoracion
    return {
        "usuario_id": c.usuario_id, "categoria": c.categoria, "titulo": c.titulo, "creador": c.creador,
        "anio": c.anio, "genero": c.genero, **c.datos_categoria(), "estado": c.estado.value,
        "progreso": {"valor_actual": c.progreso.valor_actual, "porcentaje": c.progreso.porcentaje},
        "valoracion": {"calificacion": v.calificacion, "resena": v.resena, "fecha": v.fecha} if v else None,
        "fecha_creacion": c.fecha_creacion, "fecha_actualizacion": c.fecha_actualizacion,
        "version_esquema": VERSION_ESQUEMA,
    }


def documento_a_contenido(d):
    v = d.get("valoracion")
    propios = {k: d[k] for k in ("total_paginas", "duracion_minutos", "plataforma") if k in d}
    return crear_contenido(
        d["categoria"], id=str(d["_id"]), usuario_id=d["usuario_id"], titulo=d["titulo"], creador=d.get("creador", ""),
        anio=d.get("anio"), genero=d.get("genero", ""), estado=Estado(d["estado"]),
        valor_actual=(d.get("progreso") or {}).get("valor_actual", 0),
        valoracion=Valoracion(v["calificacion"], v.get("resena", ""), v.get("fecha")) if v else None,
        fecha_creacion=d.get("fecha_creacion"), fecha_actualizacion=d.get("fecha_actualizacion"), **propios,
    )
