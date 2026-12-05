"""Crea la cuenta de prueba con contenidos de ejemplo. Si ya existe, no hace nada."""
from django.core.management.base import BaseCommand

from biblioteca.persistencia.conexion import ConexionMongoDB
from biblioteca.persistencia.semilla import sembrar


class Command(BaseCommand):
    help = "Crea la cuenta de prueba de la demostración"

    def handle(self, *args, **opciones):
        n = sembrar(ConexionMongoDB.obtener())
        self.stdout.write(self.style.SUCCESS(f"Cuenta de prueba creada con {n} contenidos.") if n else "La cuenta de prueba ya existe.")
