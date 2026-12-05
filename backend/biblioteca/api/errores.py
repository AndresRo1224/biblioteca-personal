from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler

from ..servicios.errores import ErrorNegocio


def manejador(exc, contexto):
    if isinstance(exc, ErrorNegocio):
        detalle = exc.detalle if isinstance(exc.detalle, dict) else {"detail": exc.detalle}
        return Response(detalle, status=exc.estado)
    if isinstance(exc, (exceptions.NotAuthenticated, exceptions.AuthenticationFailed)):
        r = Response({"detail": "Falta el token o ya venció."}, status=401)
        r["WWW-Authenticate"] = "Bearer"
        return r
    return exception_handler(exc, contexto)
