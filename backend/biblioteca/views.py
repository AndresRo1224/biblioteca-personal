"""Módulos de catálogo, seguimiento y valoración: endpoints de la Tabla 12 del manual técnico."""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import serializers as s
from .serializers import contenido_a_json
from .servicios import ServicioBiblioteca


def servicio(request):
    return ServicioBiblioteca(request.user.id)


def validar(serializer_cls, data):
    datos = serializer_cls(data=data)
    datos.is_valid(raise_exception=True)
    return datos.validated_data


class Contenidos(APIView):
    def get(self, request):
        filtros = {k: request.query_params.get(k, "").strip() for k in ("q", "categoria", "estado")}
        return Response([contenido_a_json(c) for c in servicio(request).listar(filtros)])

    def post(self, request):
        datos = validar(s.ContenidoSerializer, request.data)
        return Response(contenido_a_json(servicio(request).registrar_contenido(datos)), status=status.HTTP_201_CREATED)


class Contenido(APIView):
    def get(self, request, id):
        return Response(contenido_a_json(servicio(request).obtener(id)))

    def put(self, request, id):
        srv = servicio(request)
        actual = srv.obtener(id)
        datos = validar(s.ContenidoSerializer, {**request.data, "categoria": actual.categoria})
        return Response(contenido_a_json(srv.editar(id, datos)))

    def delete(self, request, id):
        servicio(request).eliminar(id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class Estado(APIView):
    def patch(self, request, id):
        datos = validar(s.EstadoSerializer, request.data)
        return Response(contenido_a_json(servicio(request).cambiar_estado(id, datos["estado"])))


class Progreso(APIView):
    def put(self, request, id):
        datos = validar(s.ProgresoSerializer, request.data)
        return Response(contenido_a_json(servicio(request).actualizar_progreso(id, datos["valor"])))


class Valoracion(APIView):
    def put(self, request, id):
        datos = validar(s.ValoracionSerializer, request.data)
        return Response(contenido_a_json(servicio(request).calificar(id, datos["calificacion"], datos["resena"])))

    def delete(self, request, id):
        servicio(request).eliminar_valoracion(id)
        return Response(status=status.HTTP_204_NO_CONTENT)
