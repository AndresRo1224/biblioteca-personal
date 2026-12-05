"""Errores de negocio y su traducción a respuestas HTTP (Tabla 13 del manual técnico)."""
import logging

from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler

log = logging.getLogger("api")


class ErrorNegocio(Exception):
    def __init__(self, estado, detalle):
        super().__init__(str(detalle))
        self.estado = estado
        self.detalle = detalle


def manejador(exc, contexto):
    if isinstance(exc, ErrorNegocio):
        detalle = exc.detalle if isinstance(exc.detalle, dict) else {"detail": exc.detalle}
        return Response(detalle, status=exc.estado)
    if isinstance(exc, (exceptions.NotAuthenticated, exceptions.AuthenticationFailed)):
        r = Response({"detail": "Falta el token o ya venció."}, status=401)
        r["WWW-Authenticate"] = "Bearer"
        return r
    respuesta = exception_handler(exc, contexto)
    if respuesta is None:
        log.exception("Error interno en %s", contexto.get("view").__class__.__name__)
        return Response({"detail": "Error interno del servidor."}, status=500)
    return respuesta
