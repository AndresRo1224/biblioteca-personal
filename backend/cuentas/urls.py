from django.urls import path

from . import views

urlpatterns = [
    path("registro/", views.Registro.as_view()),
    path("login/", views.Login.as_view()),
    path("token/refresh/", views.Refrescar.as_view()),
]
