"""Tokens JWT con Simple JWT. El nombre y el correo viajan en el token para no consultar la base en cada petición."""
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from config.errores import ErrorNegocio


def emitir_tokens(usuario):
    refresh = RefreshToken.for_user(usuario)
    refresh["nombre"] = usuario.nombre
    refresh["correo"] = usuario.correo
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


def renovar_acceso(refresh):
    try:
        return str(RefreshToken(refresh).access_token)
    except TokenError:
        raise ErrorNegocio(401, "Falta el token o ya venció.")
