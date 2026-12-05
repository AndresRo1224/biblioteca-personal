"""Patrón Singleton: un solo cliente de MongoDB por proceso, que reutiliza sus conexiones."""
import logging

from django.conf import settings

log = logging.getLogger("persistencia")


class ConexionMongoDB:
    _cliente = None
    _db = None

    @classmethod
    def obtener(cls):
        if cls._db is None:
            if settings.USAR_MONGOMOCK or not settings.MONGODB_URI:
                import mongomock
                cls._cliente = mongomock.MongoClient(tz_aware=True)
                if not settings.USAR_MONGOMOCK:
                    log.warning("MONGODB_URI no está definida: se usa una base de datos en memoria.")
            else:
                from pymongo import MongoClient
                cls._cliente = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=8000, connectTimeoutMS=10000,
                                           socketTimeoutMS=30000, tz_aware=True)
            cls._db = cls._cliente[settings.MONGODB_DB_NAME]
            cls._db.usuarios.create_index("correo", unique=True)
            cls._db.contenidos.create_index([("usuario_id", 1), ("fecha_creacion", -1)])
        return cls._db

    @classmethod
    def reiniciar(cls):
        cls._cliente = None
        cls._db = None

    @classmethod
    def en_memoria(cls):
        return settings.USAR_MONGOMOCK or not settings.MONGODB_URI
