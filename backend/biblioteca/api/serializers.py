from rest_framework import serializers

CATEGORIAS = ["libro", "pelicula", "videojuego"]
ESTADOS = ["pendiente", "en_progreso", "terminado"]


class RegistroSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=80, error_messages={"blank": "Escribe tu nombre.", "required": "Escribe tu nombre."})
    correo = serializers.EmailField(error_messages={"invalid": "Escribe un correo válido.", "blank": "Escribe un correo válido.", "required": "Escribe un correo válido."})
    contrasena = serializers.CharField(min_length=8, write_only=True, error_messages={
        "min_length": "La contraseña debe tener al menos 8 caracteres.", "blank": "La contraseña debe tener al menos 8 caracteres.",
        "required": "La contraseña debe tener al menos 8 caracteres."})


class LoginSerializer(serializers.Serializer):
    correo = serializers.CharField()
    contrasena = serializers.CharField(write_only=True)


class RefrescarSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class ContenidoSerializer(serializers.Serializer):
    categoria = serializers.ChoiceField(choices=CATEGORIAS, error_messages={"invalid_choice": "Elige una categoría."})
    titulo = serializers.CharField(max_length=150, error_messages={"blank": "El título es obligatorio.", "required": "El título es obligatorio."})
    creador = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    anio = serializers.IntegerField(min_value=1800, max_value=2100, required=False, allow_null=True,
                                    error_messages={"min_value": "Revisa el año.", "max_value": "Revisa el año.", "invalid": "Revisa el año."})
    genero = serializers.CharField(max_length=60, required=False, allow_blank=True, default="")
    plataforma = serializers.CharField(max_length=60, required=False, allow_blank=True, default="")
    total = serializers.IntegerField(min_value=1, required=False, allow_null=True)

    def validate(self, datos):
        datos["titulo"] = datos["titulo"].strip()
        if datos["categoria"] == "libro" and not datos.get("total"):
            raise serializers.ValidationError({"total": "Escribe el total de páginas."})
        if datos["categoria"] == "pelicula" and not datos.get("total"):
            raise serializers.ValidationError({"total": "Escribe la duración en minutos."})
        return datos


class EstadoSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=ESTADOS, error_messages={"invalid_choice": "Estado no válido."})


class ProgresoSerializer(serializers.Serializer):
    valor = serializers.IntegerField(min_value=0, error_messages={"invalid": "Escribe un número.", "min_value": "El valor no puede ser negativo."})


class ValoracionSerializer(serializers.Serializer):
    calificacion = serializers.IntegerField(min_value=1, max_value=5, error_messages={
        "min_value": "La calificación debe estar entre 1 y 5.", "max_value": "La calificación debe estar entre 1 y 5."})
    resena = serializers.CharField(max_length=500, required=False, allow_blank=True, default="",
                                   error_messages={"max_length": "La reseña no puede superar los 500 caracteres."})
