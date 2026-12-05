"""Capa de persistencia: única que habla con MongoDB Atlas."""
from bson import ObjectId
from bson.errors import InvalidId

from .conexion import ConexionMongoDB


def _oid(valor):
    try:
        return ObjectId(valor)
    except (InvalidId, TypeError):
        return None


class RepositorioUsuarios:
    def __init__(self):
        self.col = ConexionMongoDB.obtener().usuarios

    def por_correo(self, correo):
        return self.col.find_one({"correo": correo.lower()})

    def por_id(self, usuario_id):
        oid = _oid(usuario_id)
        return self.col.find_one({"_id": oid}) if oid else None

    def crear(self, nombre, correo, contrasena_hash):
        doc = {"nombre": nombre, "correo": correo.lower(), "contrasena": contrasena_hash}
        doc["_id"] = self.col.insert_one(doc).inserted_id
        return doc


class RepositorioContenidos:
    def __init__(self):
        self.col = ConexionMongoDB.obtener().contenidos

    def listar(self, usuario_id, filtros):
        consulta = {"usuario_id": usuario_id}
        if filtros.get("categoria"):
            consulta["categoria"] = filtros["categoria"]
        if filtros.get("estado"):
            consulta["estado"] = filtros["estado"]
        if filtros.get("q"):
            consulta["titulo"] = {"$regex": filtros["q"], "$options": "i"}
        return list(self.col.find(consulta).sort("creado", -1))

    def obtener(self, usuario_id, contenido_id):
        # Siempre se filtra por el usuario: un contenido ajeno no se encuentra (RNF-05).
        oid = _oid(contenido_id)
        return self.col.find_one({"_id": oid, "usuario_id": usuario_id}) if oid else None

    def crear(self, doc):
        doc["_id"] = self.col.insert_one(doc).inserted_id
        return doc

    def actualizar(self, usuario_id, contenido_id, cambios):
        self.col.update_one({"_id": _oid(contenido_id), "usuario_id": usuario_id}, {"$set": cambios})
        return self.obtener(usuario_id, contenido_id)

    def eliminar(self, usuario_id, contenido_id):
        oid = _oid(contenido_id)
        return bool(oid) and self.col.delete_one({"_id": oid, "usuario_id": usuario_id}).deleted_count == 1
