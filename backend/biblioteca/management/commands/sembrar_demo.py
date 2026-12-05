"""Aplica las migraciones pendientes y crea la cuenta de prueba si no existe."""
from django.core.management import call_command
from django.core.management.base import BaseCommand

from persistencia.semilla import sembrar


class Command(BaseCommand):
    help = "Prepara la base de datos: migraciones pendientes y cuenta de prueba"

    def handle(self, *args, **opciones):
        call_command("migrar", stdout=self.stdout)
        n = sembrar()
        self.stdout.write(self.style.SUCCESS(f"Cuenta de prueba creada con {n} contenidos.") if n else "La cuenta de prueba ya existe.")
