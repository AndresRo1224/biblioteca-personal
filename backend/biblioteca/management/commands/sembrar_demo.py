"""Aplica las migraciones pendientes y crea la cuenta de prueba si no existe."""
import faulthandler
import os
import sys

from django.core.management import call_command
from django.core.management.base import BaseCommand

from persistencia.conexion import ConexionMongoDB
from persistencia.semilla import sembrar

ESPERA_MAXIMA = 90  # segundos; si la base no responde, el despliegue falla con el detalle del bloqueo


class Command(BaseCommand):
    help = "Prepara la base de datos: migraciones pendientes y cuenta de prueba"

    def handle(self, *args, **opciones):
        faulthandler.dump_traceback_later(ESPERA_MAXIMA, exit=True, file=sys.stderr)
        try:
            self.stdout.write("Conectando con la base de datos...")
            ConexionMongoDB.obtener()
            self.stdout.write("Conexión establecida." if not ConexionMongoDB.en_memoria() else "Base de datos en memoria.")
            call_command("migrar", stdout=self.stdout)
            n = sembrar()
            self.stdout.write(self.style.SUCCESS(f"Cuenta de prueba creada con {n} contenidos.") if n else "La cuenta de prueba ya existe.")
        finally:
            faulthandler.cancel_dump_traceback_later()
        if os.getenv("PROBAR_CATALOGO") == "1":
            try:
                call_command("probar_catalogo", stdout=self.stdout)
            except Exception as e:  # la prueba de los catálogos nunca debe impedir el arranque
                self.stdout.write(f"[catálogo] no se pudo probar: {e}")
