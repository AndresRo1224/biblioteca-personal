"""Búsqueda en catálogos externos para completar el formulario de un contenido nuevo."""
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .servicio import ServicioCatalogo


class ConsultaSerializer(serializers.Serializer):
    categoria = serializers.ChoiceField(choices=["libro", "pelicula", "videojuego"],
                                        error_messages={"invalid_choice": "La categoría debe ser libro, película o videojuego."})
    q = serializers.CharField(min_length=2, max_length=100,
                              error_messages={"min_length": "Escribe al menos 2 caracteres.",
                                              "blank": "Escribe al menos 2 caracteres.",
                                              "required": "Escribe el título que quieres buscar."})


class Buscar(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "catalogo"

    def get(self, request):
        consulta = ConsultaSerializer(data=request.query_params)
        consulta.is_valid(raise_exception=True)
        datos = consulta.validated_data
        return Response({"resultados": ServicioCatalogo().buscar(datos["categoria"], datos["q"])})
