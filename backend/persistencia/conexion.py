"""Patrón Singleton: un solo cliente de MongoDB por proceso, que reutiliza sus conexiones."""
import logging
import threading

from django.conf import settings

log = logging.getLogger("persistencia")


class ConexionMongoDB:
    _cliente = None
    _db = None
    _candado = threading.Lock()  # el servidor atiende peticiones en varios hilos

    @classmethod
    def obtener(cls):
        if cls._db is None:
            with cls._candado:
                if cls._db is None:
                    cls._crear()
        return cls._db

    @classmethod
    def _crear(cls):
        if settings.USAR_MONGOMOCK or not settings.MONGODB_URI:
            import mongomock
            cliente = mongomock.MongoClient(tz_aware=True)
            if not settings.USAR_MONGOMOCK:
                log.warning("MONGODB_URI no está definida: se usa una base de datos en memoria.")
        else:
            from pymongo import MongoClient
            cliente = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=8000, connectTimeoutMS=10000,
                                  socketTimeoutMS=30000, tz_aware=True)
        db = cliente[settings.MONGODB_DB_NAME]
        db.usuarios.create_index("correo", unique=True)
        db.contenidos.create_index([("usuario_id", 1), ("fecha_creacion", -1)])
        cls._cliente, cls._db = cliente, db

    @classmethod
    def reiniciar(cls):
        cls._cliente = None
        cls._db = None

    @classmethod
    def en_memoria(cls):
        return settings.USAR_MONGOMOCK or not settings.MONGODB_URI
