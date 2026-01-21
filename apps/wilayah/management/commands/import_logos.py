import os
from django.core.management.base import BaseCommand
from django.core.files import File
from apps.wilayah.models import Wilayah, WilayahLogo


class Command(BaseCommand):
    help = 'Import province logos from image directory'

    def add_arguments(self, parser):
        parser.add_argument('logo_dir', type=str, help='Path to logo images directory')

    def handle(self, *args, **options):
        logo_dir = options['logo_dir']
        self.stdout.write(f'Reading logos from {logo_dir}...')

        if not os.path.isdir(logo_dir):
            self.stdout.write(self.style.ERROR(f'Directory not found: {logo_dir}'))
            return

        created = 0
        for filename in os.listdir(logo_dir):
            if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                continue

            # Extract kode from filename (e.g., "11.png" -> "11")
            kode = os.path.splitext(filename)[0]

            try:
                wilayah = Wilayah.objects.get(kode=kode)
            except Wilayah.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'Wilayah not found: {kode}'))
                continue

            filepath = os.path.join(logo_dir, filename)
            with open(filepath, 'rb') as f:
                logo, is_created = WilayahLogo.objects.update_or_create(
                    wilayah=wilayah,
                    defaults={}
                )
                logo.image.save(filename, File(f), save=True)
                if is_created:
                    created += 1

        self.stdout.write(self.style.SUCCESS(f'Imported {created} logo records'))
