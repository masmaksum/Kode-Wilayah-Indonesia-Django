import re
from django.core.management.base import BaseCommand
from apps.wilayah.models import Wilayah


class Command(BaseCommand):
    help = 'Import wilayah data from SQL file'

    def add_arguments(self, parser):
        parser.add_argument('sql_file', type=str, help='Path to wilayah.sql file')

    def handle(self, *args, **options):
        sql_file = options['sql_file']
        self.stdout.write(f'Reading {sql_file}...')

        # Read and parse SQL file
        with open(sql_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Pattern untuk match INSERT values - handle escaped quotes
        pattern = r"\('([^']+)','((?:[^']|'')+)'\)"
        matches = re.findall(pattern, content)

        self.stdout.write(f'Found {len(matches)} records')

        # Parse and sort by level
        records = []
        for kode, nama in matches:
            nama = nama.replace("''", "'")  # Unescape single quotes
            level = kode.count('.') + 1
            parent_kode = '.'.join(kode.split('.')[:-1]) if '.' in kode else None
            records.append({
                'kode': kode,
                'nama': nama,
                'level': level,
                'parent_kode': parent_kode,
            })

        # Sort by level to ensure parents exist before children
        records.sort(key=lambda x: x['level'])

        # Import by level
        created = 0
        for record in records:
            parent = None
            if record['parent_kode']:
                try:
                    parent = Wilayah.objects.get(kode=record['parent_kode'])
                except Wilayah.DoesNotExist:
                    self.stdout.write(
                        self.style.WARNING(f"Parent not found: {record['parent_kode']}")
                    )

            _, is_created = Wilayah.objects.update_or_create(
                kode=record['kode'],
                defaults={
                    'nama': record['nama'],
                    'level': record['level'],
                    'parent': parent,
                }
            )
            if is_created:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Imported {created} new wilayah records'))
