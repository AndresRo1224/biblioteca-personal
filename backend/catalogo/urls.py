from django.urls import path

from . import views

urlpatterns = [path("buscar/", views.Buscar.as_view())]
