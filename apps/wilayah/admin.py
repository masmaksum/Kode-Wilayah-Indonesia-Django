from django.contrib import admin
from .models import Wilayah, WilayahDetail, WilayahPenduduk, WilayahLuas, WilayahPulau, WilayahLogo


@admin.register(Wilayah)
class WilayahAdmin(admin.ModelAdmin):
    list_display = ['kode', 'nama', 'level', 'parent']
    list_filter = ['level']
    search_fields = ['kode', 'nama']
    raw_id_fields = ['parent']


@admin.register(WilayahDetail)
class WilayahDetailAdmin(admin.ModelAdmin):
    list_display = ['wilayah', 'ibu_kota', 'tanggal_pembentukan']
    search_fields = ['wilayah__nama', 'ibu_kota']


@admin.register(WilayahPenduduk)
class WilayahPendudukAdmin(admin.ModelAdmin):
    list_display = ['wilayah', 'jumlah', 'pria', 'wanita', 'tahun']
    search_fields = ['wilayah__nama']


@admin.register(WilayahLuas)
class WilayahLuasAdmin(admin.ModelAdmin):
    list_display = ['wilayah', 'luas']
    search_fields = ['wilayah__nama']


@admin.register(WilayahPulau)
class WilayahPulauAdmin(admin.ModelAdmin):
    list_display = ['wilayah', 'jumlah_pulau', 'pulau_bernama', 'pulau_tanpa_nama']
    search_fields = ['wilayah__nama']


@admin.register(WilayahLogo)
class WilayahLogoAdmin(admin.ModelAdmin):
    list_display = ['wilayah', 'image']
    search_fields = ['wilayah__nama']
