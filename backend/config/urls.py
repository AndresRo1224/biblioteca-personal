from django.urls import include, path

from .views import salud

urlpatterns = [
    path("api/", salud),
    path("api/auth/", include("cuentas.urls")),
    path("api/contenidos/", include("biblioteca.urls")),
    path("api/catalogo/", include("catalogo.urls")),
]
