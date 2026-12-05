from rest_framework import serializers

from .dominio.modelo import CATEGORIAS, Estado

ESTADOS = [e.value for e in Estado]


def contenido_a_json(c):
    """Representación del contenido en la API, con el progreso y la valoración incrustados."""
    v = c.valoracion
    return {
        "id": c.id, "categoria": c.categoria, "titulo": c.titulo, "creador": c.creador, "anio": c.anio,
        "genero": c.genero, **c.datos_categoria(), "estado": c.estado.value,
        "progreso": {"valor_actual": c.progreso.valor_actual, "porcentaje": c.progreso.porcentaje,
                     "total": c.progreso.estrategia.tope()},
        "valoracion": {"calificacion": v.calificacion, "resena": v.resena,
                       "fecha": v.fecha.isoformat() if v.fecha else None} if v else None,
        "fecha_creacion": c.fecha_creacion.isoformat(), "fecha_actualizacion": c.fecha_actualizacion.isoformat(),
    }


class ContenidoSerializer(serializers.Serializer):
    categoria = serializers.ChoiceField(choices=list(CATEGORIAS), error_messages={"invalid_choice": "Elige una categoría.",
                                                                                 "required": "Elige una categoría."})
    titulo = serializers.CharField(max_length=150, error_messages={"blank": "El título es obligatorio.", "required": "El título es obligatorio."})
    creador = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    anio = serializers.IntegerField(min_value=1800, max_value=2100, required=False, allow_null=True, default=None,
                                    error_messages={"min_value": "Revisa el año.", "max_value": "Revisa el año.", "invalid": "Revisa el año."})
    genero = serializers.CharField(max_length=60, required=False, allow_blank=True, default="")
    total_paginas = serializers.IntegerField(min_value=1, max_value=100000, required=False, allow_null=True,
                                             error_messages={"min_value": "Escribe el total de páginas.", "invalid": "Escribe el total de páginas."})
    duracion_minutos = serializers.IntegerField(min_value=1, max_value=10000, required=False, allow_null=True,
                                                error_messages={"min_value": "Escribe la duración en minutos.", "invalid": "Escribe la duración en minutos."})
    plataforma = serializers.CharField(max_length=60, required=False, allow_blank=True, allow_null=True)

    def validate(self, datos):
        cat = datos["categoria"]
        if cat == "libro" and not datos.get("total_paginas"):
            raise serializers.ValidationError({"total_paginas": ["Escribe el total de páginas."]})
        if cat == "pelicula" and not datos.get("duracion_minutos"):
            raise serializers.ValidationError({"duracion_minutos": ["Escribe la duración en minutos."]})
        propios = {"libro": ["total_paginas"], "pelicula": ["duracion_minutos"], "videojuego": ["plataforma"]}[cat]
        for campo in ("total_paginas", "duracion_minutos", "plataforma"):
            if campo not in propios:
                datos.pop(campo, None)
        if cat == "videojuego":
            datos["plataforma"] = datos.get("plataforma") or ""
        return datos


class EstadoSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=ESTADOS, error_messages={"invalid_choice": "Estado no válido.", "required": "Estado no válido."})


class ProgresoSerializer(serializers.Serializer):
    valor = serializers.IntegerField(min_value=0, error_messages={"invalid": "Escribe un número entero.",
                                                                  "min_value": "El valor no puede ser negativo.",
                                                                  "required": "Escribe el avance."})


class ValoracionSerializer(serializers.Serializer):
    calificacion = serializers.IntegerField(min_value=1, max_value=5, error_messages={
        "min_value": "La calificación debe estar entre 1 y 5.", "max_value": "La calificación debe estar entre 1 y 5.",
        "invalid": "La calificación debe estar entre 1 y 5.", "required": "La calificación debe estar entre 1 y 5."})
    resena = serializers.CharField(max_length=500, required=False, allow_blank=True, default="",
                                   error_messages={"max_length": "La reseña no puede superar los 500 caracteres."})
