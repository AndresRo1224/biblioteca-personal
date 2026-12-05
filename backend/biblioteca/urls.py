from django.urls import path

from . import views

urlpatterns = [
    path("", views.Contenidos.as_view()),
    path("<str:id>/", views.Contenido.as_view()),
    path("<str:id>/estado/", views.Estado.as_view()),
    path("<str:id>/progreso/", views.Progreso.as_view()),
    path("<str:id>/valoracion/", views.Valoracion.as_view()),
]
