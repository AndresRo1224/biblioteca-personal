from rest_framework import serializers

MSG_CLAVE = "La contraseña debe tener al menos 8 caracteres."


class RegistroSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=80, error_messages={"blank": "Escribe tu nombre.", "required": "Escribe tu nombre."})
    correo = serializers.EmailField(error_messages={"invalid": "Escribe un correo válido.", "blank": "Escribe un correo válido.",
                                                    "required": "Escribe un correo válido."})
    contrasena = serializers.CharField(min_length=8, max_length=128, write_only=True, trim_whitespace=False,
                                       error_messages={"min_length": MSG_CLAVE, "blank": MSG_CLAVE, "required": MSG_CLAVE})


class LoginSerializer(serializers.Serializer):
    correo = serializers.CharField(error_messages={"blank": "Escribe tu correo.", "required": "Escribe tu correo."})
    contrasena = serializers.CharField(write_only=True, trim_whitespace=False,
                                       error_messages={"blank": "Escribe tu contraseña.", "required": "Escribe tu contraseña."})


class RefrescarSerializer(serializers.Serializer):
    refresh = serializers.CharField()
