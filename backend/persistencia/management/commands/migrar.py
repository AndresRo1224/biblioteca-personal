from django.core.management.base import BaseCommand

from persistencia.migrador import migrar


class Command(BaseCommand):
    help = "Aplica los scripts pendientes de backend/migraciones/"

    def handle(self, *args, **opciones):
        migrar(self.stdout.write)
