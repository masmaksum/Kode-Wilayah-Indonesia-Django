import re
from django.core.management.base import BaseCommand
from apps.wilayah.models import Wilayah, WilayahDetail


class Command(BaseCommand):
    help = 'Import wilayah detail (level 1 & 2) from SQL file'

    def add_arguments(self, parser):
        parser.add_argument('sql_file', type=str, help='Path to wilayah_level_1_2.sql')

    def handle(self, *args, **options):
        sql_file = options['sql_file']
        self.stdout.write(f'Reading {sql_file}...')

        with open(sql_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Pattern for wilayah_level_1_2 table
        pattern = r"\('([^']+)','((?:[^']|'')*?)','((?:[^']|'')*?)','((?:[^']|'')*?)','((?:[^']|'')*?)'\)"
        matches = re.findall(pattern, content)

        self.stdout.write(f'Found {len(matches)} records')

        created = 0
        for match in matches:
            kode, dasar_hukum, tgl, ibu_kota, keterangan = match

            try:
                wilayah = Wilayah.objects.get(kode=kode)
            except Wilayah.DoesNotExist:
                continue

            # Parse date
            tanggal = None
            if tgl and tgl != 'NULL':
                try:
                    from datetime import datetime
                    tanggal = datetime.strptime(tgl, '%Y-%m-%d').date()
                except:
                    pass

            _, is_created = WilayahDetail.objects.update_or_create(
                wilayah=wilayah,
                defaults={
                    'dasar_hukum': dasar_hukum.replace("''", "'") if dasar_hukum else None,
                    'tanggal_pembentukan': tanggal,
                    'ibu_kota': ibu_kota.replace("''", "'") if ibu_kota else None,
                    'keterangan': keterangan.replace("''", "'") if keterangan else None,
                }
            )
            if is_created:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Imported {created} detail records'))
