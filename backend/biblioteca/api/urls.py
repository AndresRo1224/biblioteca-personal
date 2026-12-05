from django.urls import path

from . import views as v

urlpatterns = [
    path("", v.Salud.as_view()),
    path("auth/registro/", v.Registro.as_view()),
    path("auth/login/", v.Login.as_view()),
    path("auth/token/refresh/", v.Refrescar.as_view()),
    path("contenidos/", v.Contenidos.as_view()),
    path("contenidos/<str:id>/", v.Contenido.as_view()),
    path("contenidos/<str:id>/estado/", v.Estado.as_view()),
    path("contenidos/<str:id>/progreso/", v.Progreso.as_view()),
    path("contenidos/<str:id>/valoracion/", v.Valoracion.as_view()),
]
