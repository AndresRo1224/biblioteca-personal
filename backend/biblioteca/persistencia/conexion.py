"""Patrón Singleton: un solo cliente de MongoDB para todas las peticiones."""
from django.conf import settings


class ConexionMongoDB:
    _cliente = None
    _db = None

    @classmethod
    def obtener(cls):
        if cls._db is None:
            en_memoria = settings.USAR_MONGOMOCK or not settings.MONGODB_URI
            if en_memoria:
                # Sin MONGODB_URI se usa una base en memoria (solo para pruebas o demostración).
                import mongomock
                cls._cliente = mongomock.MongoClient()
            else:
                from pymongo import MongoClient
                cls._cliente = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=8000)
            cls._db = cls._cliente[settings.MONGODB_DB_NAME]
            cls._db.usuarios.create_index("correo", unique=True)
            cls._db.contenidos.create_index([("usuario_id", 1), ("creado", -1)])
            if en_memoria and not settings.USAR_MONGOMOCK:
                from .semilla import sembrar
                sembrar(cls._db)
        return cls._db

    @classmethod
    def reiniciar(cls):
        cls._cliente = None
        cls._db = None
