import re
from django.core.management.base import BaseCommand
from apps.wilayah.models import Wilayah
from apps.postal.models import WilayahKodepos


class Command(BaseCommand):
    help = 'Import postal codes from SQL file'

    def add_arguments(self, parser):
        parser.add_argument('sql_file', type=str, help='Path to wilayah_kodepos.sql')

    def handle(self, *args, **options):
        sql_file = options['sql_file']
        self.stdout.write(f'Reading {sql_file}...')

        with open(sql_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Pattern: (kode_wilayah, kodepos)
        pattern = r"\('([^']+)','(\d+)'\)"
        matches = re.findall(pattern, content)

        self.stdout.write(f'Found {len(matches)} records')

        created = 0
        skipped = 0
        for kode, kodepos in matches:
            try:
                wilayah = Wilayah.objects.get(kode=kode)
            except Wilayah.DoesNotExist:
                skipped += 1
                continue

            _, is_created = WilayahKodepos.objects.update_or_create(
                wilayah=wilayah,
                defaults={'kodepos': kodepos}
            )
            if is_created:
                created += 1

        self.stdout.write(self.style.SUCCESS(
            f'Imported {created} kodepos records (skipped {skipped})'
        ))
