from django.conf import settings
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def salud(request):
    """Estado del servicio; Render lo usa para saber si la API responde."""
    en_atlas = bool(settings.MONGODB_URI) and not settings.USAR_MONGOMOCK
    return Response({"estado": "ok", "version": settings.VERSION, "base_de_datos": "MongoDB Atlas" if en_atlas else "en memoria"})
