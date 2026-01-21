from django.contrib.gis.db import models as gis_models
from apps.wilayah.models import Wilayah


class WilayahBoundary(gis_models.Model):
    """Geographic boundary (polygon) untuk wilayah."""
    wilayah = gis_models.OneToOneField(
        Wilayah, on_delete=gis_models.CASCADE, primary_key=True, related_name='boundary'
    )
    geom = gis_models.MultiPolygonField(srid=4326, blank=True, null=True)
    center = gis_models.PointField(srid=4326, blank=True, null=True)

    class Meta:
        db_table = 'wilayah_boundary'

    def __str__(self):
        return f"Boundary: {self.wilayah.nama}"
