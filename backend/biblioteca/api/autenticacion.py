"""Autenticación con tokens JWT: acceso de 5 minutos y renovación de 1 día."""
import datetime as dt

import jwt
from django.conf import settings
from rest_framework import authentication, exceptions

ALG = "HS256"
MSG = "Falta el token o ya venció."


class UsuarioToken:
    is_authenticated = True

    def __init__(self, datos):
        self.id = datos["sub"]
        self.nombre = datos.get("nombre", "")
        self.correo = datos.get("correo", "")


def _emitir(usuario, tipo, duracion):
    ahora = dt.datetime.now(dt.timezone.utc)
    datos = {"sub": str(usuario["_id"]), "nombre": usuario["nombre"], "correo": usuario["correo"],
             "tipo": tipo, "iat": ahora, "exp": ahora + duracion}
    return jwt.encode(datos, settings.SECRET_KEY, algorithm=ALG)


def emitir_tokens(usuario):
    return {
        "access": _emitir(usuario, "acceso", dt.timedelta(minutes=settings.JWT_ACCESO_MINUTOS)),
        "refresh": _emitir(usuario, "renovacion", dt.timedelta(days=settings.JWT_RENOVACION_DIAS)),
    }


def decodificar(token, tipo):
    try:
        datos = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALG])
    except jwt.PyJWTError:
        raise exceptions.AuthenticationFailed(MSG)
    if datos.get("tipo") != tipo:
        raise exceptions.AuthenticationFailed(MSG)
    return datos


def renovar_acceso(refresh):
    datos = decodificar(refresh, "renovacion")
    usuario = {"_id": datos["sub"], "nombre": datos["nombre"], "correo": datos["correo"]}
    return _emitir(usuario, "acceso", dt.timedelta(minutes=settings.JWT_ACCESO_MINUTOS))


class AutenticacionJWT(authentication.BaseAuthentication):
    def authenticate(self, request):
        cabecera = request.headers.get("Authorization", "")
        if not cabecera.startswith("Bearer "):
            return None
        datos = decodificar(cabecera[7:].strip(), "acceso")
        return UsuarioToken(datos), None

    def authenticate_header(self, request):
        return "Bearer"
