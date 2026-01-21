import os
import re
from django.core.management.base import BaseCommand
from django.contrib.gis.geos import GEOSGeometry, MultiPolygon, Point
from apps.wilayah.models import Wilayah
from apps.boundaries.models import WilayahBoundary


class Command(BaseCommand):
    help = 'Import geographic boundaries from SQL files'

    def add_arguments(self, parser):
        parser.add_argument('sql_dir', type=str, help='Path to boundaries SQL directory')

    def handle(self, *args, **options):
        sql_dir = options['sql_dir']
        self.stdout.write(f'Reading boundaries from {sql_dir}...')

        if not os.path.isdir(sql_dir):
            self.stdout.write(self.style.ERROR(f'Directory not found: {sql_dir}'))
            return

        # Load valid wilayah kodes
        valid_kodes = set(Wilayah.objects.values_list('kode', flat=True))
        self.stdout.write(f'Loaded {len(valid_kodes)} valid wilayah codes')

        # Process all SQL files
        sql_files = [f for f in os.listdir(sql_dir) if f.endswith('.sql')]
        self.stdout.write(f'Found {len(sql_files)} SQL files')

        created = 0
        skipped = 0

        for sql_file in sorted(sql_files):
            filepath = os.path.join(sql_dir, sql_file)
            self.stdout.write(f'Processing {sql_file}...')

            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            # Pattern for boundary data
            # Format varies, try multiple patterns
            patterns = [
                r"\('([^']+)',\s*ST_GeomFromText\('([^']+)',\s*4326\)\)",
                r"\('([^']+)',\s*'([^']+)'\)",
            ]

            for pattern in patterns:
                matches = re.findall(pattern, content)
                if matches:
                    break

            for kode, geom_text in matches:
                if kode not in valid_kodes:
                    skipped += 1
                    continue

                try:
                    wilayah = Wilayah.objects.get(kode=kode)

                    # Parse geometry
                    if 'MULTIPOLYGON' in geom_text or 'POLYGON' in geom_text:
                        geom = GEOSGeometry(geom_text, srid=4326)
                        if geom.geom_type == 'Polygon':
                            geom = MultiPolygon(geom)

                        # Calculate center
                        center = geom.centroid

                        WilayahBoundary.objects.update_or_create(
                            wilayah=wilayah,
                            defaults={
                                'geom': geom,
                                'center': center,
                            }
                        )
                        created += 1

                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'Error {kode}: {e}'))
                    continue

        self.stdout.write(self.style.SUCCESS(
            f'Imported {created} boundaries (skipped {skipped})'
        ))
