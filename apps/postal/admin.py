from django.contrib import admin
from .models import WilayahKodepos


@admin.register(WilayahKodepos)
class WilayahKodeposAdmin(admin.ModelAdmin):
    list_display = ['wilayah', 'kodepos']
    search_fields = ['wilayah__nama', 'kodepos']
