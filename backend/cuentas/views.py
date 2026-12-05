"""Módulo de cuenta: registro, inicio de sesión y renovación del token (RF-01 y RF-02).
Cerrar sesión no necesita una ruta: el frontend borra los tokens guardados."""
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import LoginSerializer, RefrescarSerializer, RegistroSerializer
from .servicios import ServicioUsuarios
from .tokens import emitir_tokens, renovar_acceso


def _usuario(u):
    return {"nombre": u.nombre, "correo": u.correo}


class Publica(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []


class Registro(Publica):
    def post(self, request):
        datos = RegistroSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        u = ServicioUsuarios().registrar(**datos.validated_data)
        return Response({**emitir_tokens(u), "usuario": _usuario(u)}, status=status.HTTP_201_CREATED)


class Login(Publica):
    def post(self, request):
        datos = LoginSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        u = ServicioUsuarios().autenticar(**datos.validated_data)
        return Response({**emitir_tokens(u), "usuario": _usuario(u)})


class Refrescar(Publica):
    def post(self, request):
        datos = RefrescarSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        return Response({"access": renovar_acceso(datos.validated_data["refresh"])})
