"""Capa de presentación: endpoints REST de la Tabla 12 del manual técnico."""
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from ..servicios.biblioteca import ServicioBiblioteca
from ..servicios.usuarios import ServicioUsuarios
from . import serializers as s
from .autenticacion import emitir_tokens, renovar_acceso


def _usuario_json(u):
    return {"nombre": u["nombre"], "correo": u["correo"]}


class Salud(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        from django.conf import settings
        en_atlas = bool(settings.MONGODB_URI) and not settings.USAR_MONGOMOCK
        return Response({"estado": "ok", "servicio": "API biblioteca personal", "base_de_datos": "MongoDB Atlas" if en_atlas else "en memoria"})


class Registro(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        datos = s.RegistroSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        u = ServicioUsuarios().registrar(**datos.validated_data)
        return Response({**emitir_tokens(u), "usuario": _usuario_json(u)}, status=status.HTTP_201_CREATED)


class Login(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        datos = s.LoginSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        u = ServicioUsuarios().autenticar(**datos.validated_data)
        return Response({**emitir_tokens(u), "usuario": _usuario_json(u)})


class Refrescar(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        datos = s.RefrescarSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        return Response({"access": renovar_acceso(datos.validated_data["refresh"])})


class Contenidos(APIView):
    def get(self, request):
        filtros = {k: request.query_params.get(k, "").strip() for k in ("q", "categoria", "estado")}
        return Response(ServicioBiblioteca(request.user.id).listar(filtros))

    def post(self, request):
        datos = s.ContenidoSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        return Response(ServicioBiblioteca(request.user.id).registrar_contenido(datos.validated_data), status=status.HTTP_201_CREATED)


class Contenido(APIView):
    def get(self, request, id):
        return Response(ServicioBiblioteca(request.user.id).obtener(id))

    def put(self, request, id):
        servicio = ServicioBiblioteca(request.user.id)
        actual = servicio.obtener(id)
        datos = s.ContenidoSerializer(data={**request.data, "categoria": actual["categoria"]})
        datos.is_valid(raise_exception=True)
        return Response(servicio.editar(id, datos.validated_data))

    def delete(self, request, id):
        ServicioBiblioteca(request.user.id).eliminar(id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class Estado(APIView):
    def patch(self, request, id):
        datos = s.EstadoSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        return Response(ServicioBiblioteca(request.user.id).cambiar_estado(id, datos.validated_data["estado"]))


class Progreso(APIView):
    def put(self, request, id):
        datos = s.ProgresoSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        return Response(ServicioBiblioteca(request.user.id).actualizar_progreso(id, datos.validated_data["valor"]))


class Valoracion(APIView):
    def put(self, request, id):
        datos = s.ValoracionSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        v = datos.validated_data
        return Response(ServicioBiblioteca(request.user.id).valorar(id, v["calificacion"], v["resena"]))

    def delete(self, request, id):
        ServicioBiblioteca(request.user.id).eliminar_valoracion(id)
        return Response(status=status.HTTP_204_NO_CONTENT)
