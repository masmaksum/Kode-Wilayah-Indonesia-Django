import re
from django.core.management.base import BaseCommand
from apps.wilayah.models import Wilayah, WilayahPenduduk


class Command(BaseCommand):
    help = 'Import population data from SQL file'

    def add_arguments(self, parser):
        parser.add_argument('sql_file', type=str, help='Path to wilayah_penduduk.sql')

    def handle(self, *args, **options):
        sql_file = options['sql_file']
        self.stdout.write(f'Reading {sql_file}...')

        with open(sql_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Pattern: (kode, jumlah, pria, wanita, tahun)
        pattern = r"\('([^']+)',(\d+),(\d+),(\d+),(\d+)\)"
        matches = re.findall(pattern, content)

        self.stdout.write(f'Found {len(matches)} records')

        created = 0
        for kode, jumlah, pria, wanita, tahun in matches:
            try:
                wilayah = Wilayah.objects.get(kode=kode)
            except Wilayah.DoesNotExist:
                continue

            _, is_created = WilayahPenduduk.objects.update_or_create(
                wilayah=wilayah,
                defaults={
                    'jumlah': int(jumlah),
                    'pria': int(pria),
                    'wanita': int(wanita),
                    'tahun': int(tahun),
                }
            )
            if is_created:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Imported {created} penduduk records'))
