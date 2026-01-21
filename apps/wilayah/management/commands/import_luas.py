import re
from decimal import Decimal
from django.core.management.base import BaseCommand
from apps.wilayah.models import Wilayah, WilayahLuas


def normalize_kode(kode):
    """Normalize kode format: 11.1 -> 11.01, 11.1.1 -> 11.01.01"""
    parts = kode.split('.')
    if len(parts) == 1:
        return kode
    elif len(parts) == 2:
        return f"{parts[0]}.{parts[1].zfill(2)}"
    elif len(parts) == 3:
        return f"{parts[0]}.{parts[1].zfill(2)}.{parts[2].zfill(2)}"
    elif len(parts) == 4:
        return f"{parts[0]}.{parts[1].zfill(2)}.{parts[2].zfill(2)}.{parts[3].zfill(4)}"
    return kode


class Command(BaseCommand):
    help = 'Import area data from SQL file'

    def add_arguments(self, parser):
        parser.add_argument('sql_file', type=str, help='Path to wilayah_luas.sql')

    def handle(self, *args, **options):
        sql_file = options['sql_file']
        self.stdout.write(f'Reading {sql_file}...')

        with open(sql_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Pattern: (kode, luas)
        pattern = r"\('([^']+)',([0-9.]+)\)"
        matches = re.findall(pattern, content)

        self.stdout.write(f'Found {len(matches)} records')

        created = 0
        skipped = 0
        for kode, luas in matches:
            normalized = normalize_kode(kode)
            try:
                wilayah = Wilayah.objects.get(kode=normalized)
            except Wilayah.DoesNotExist:
                skipped += 1
                continue

            _, is_created = WilayahLuas.objects.update_or_create(
                wilayah=wilayah,
                defaults={'luas': Decimal(luas)}
            )
            if is_created:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Imported {created} luas records (skipped {skipped})'))
