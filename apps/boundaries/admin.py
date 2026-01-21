from django.contrib.gis import admin
from .models import WilayahBoundary


@admin.register(WilayahBoundary)
class WilayahBoundaryAdmin(admin.GISModelAdmin):
    list_display = ['wilayah']
    search_fields = ['wilayah__nama', 'wilayah__kode']
