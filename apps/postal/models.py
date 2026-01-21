from django.db import models
from apps.wilayah.models import Wilayah


class WilayahKodepos(models.Model):
    """Mapping kode pos ke wilayah."""
    wilayah = models.OneToOneField(
        Wilayah, on_delete=models.CASCADE, primary_key=True, related_name='kodepos'
    )
    kodepos = models.CharField(max_length=10)

    class Meta:
        db_table = 'wilayah_kodepos'

    def __str__(self):
        return f"{self.wilayah.nama}: {self.kodepos}"
