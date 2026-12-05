"""Capa de persistencia: la única que lee y escribe en MongoDB Atlas."""
import re

from bson import ObjectId
from bson.errors import InvalidId

from .conexion import ConexionMongoDB
from .mapeo import contenido_a_documento, documento_a_contenido, documento_a_usuario, usuario_a_documento


def _oid(valor):
    try:
        return ObjectId(valor)
    except (InvalidId, TypeError):
        return None


class RepositorioUsuarios:
    def __init__(self):
        self.col = ConexionMongoDB.obtener().usuarios

    def buscar_por_correo(self, correo):
        d = self.col.find_one({"correo": correo.strip().lower()})
        return documento_a_usuario(d) if d else None

    def buscar_por_id(self, usuario_id):
        oid = _oid(usuario_id)
        d = self.col.find_one({"_id": oid}) if oid else None
        return documento_a_usuario(d) if d else None

    def crear(self, usuario):
        usuario.id = str(self.col.insert_one(usuario_a_documento(usuario)).inserted_id)
        return usuario


class RepositorioContenidos:
    def __init__(self):
        self.col = ConexionMongoDB.obtener().contenidos

    def listar(self, usuario_id, filtros=None):
        filtros = filtros or {}
        consulta = {"usuario_id": usuario_id}
        if filtros.get("categoria"):
            consulta["categoria"] = filtros["categoria"]
        if filtros.get("estado"):
            consulta["estado"] = filtros["estado"]
        if filtros.get("q"):
            consulta["titulo"] = {"$regex": re.escape(filtros["q"]), "$options": "i"}
        return [documento_a_contenido(d) for d in self.col.find(consulta).sort("fecha_creacion", -1)]

    def buscar(self, contenido_id, usuario_id):
        # Siempre se filtra por el usuario: un contenido ajeno no se encuentra (RNF-05).
        oid = _oid(contenido_id)
        d = self.col.find_one({"_id": oid, "usuario_id": usuario_id}) if oid else None
        return documento_a_contenido(d) if d else None

    def crear(self, contenido):
        contenido.id = str(self.col.insert_one(contenido_a_documento(contenido)).inserted_id)
        return contenido

    def guardar(self, contenido):
        self.col.replace_one({"_id": ObjectId(contenido.id), "usuario_id": contenido.usuario_id}, contenido_a_documento(contenido))
        return contenido

    def eliminar(self, contenido_id, usuario_id):
        oid = _oid(contenido_id)
        return bool(oid) and self.col.delete_one({"_id": oid, "usuario_id": usuario_id}).deleted_count == 1
