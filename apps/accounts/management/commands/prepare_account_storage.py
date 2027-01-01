from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = "Prepare the private PostgreSQL schema used by hosted VESNA accounts."

    def handle(self, *args, **options):
        if not settings.VESNA_ACCOUNTS_ENABLED or connection.vendor != "postgresql":
            return
        schema = connection.ops.quote_name(settings.VESNA_DATABASE_SCHEMA)
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
            cursor.execute(f"REVOKE ALL ON SCHEMA {schema} FROM PUBLIC")
        self.stdout.write(self.style.SUCCESS("VESNA PostgreSQL storage is ready."))
