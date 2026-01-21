# Boundaries utilities
from django.contrib.gis.geos import GEOSGeometry, MultiPolygon


def parse_wkt(wkt_string, srid=4326):
    """Parse WKT string to GEOS geometry."""
    try:
        geom = GEOSGeometry(wkt_string, srid=srid)
        if geom.geom_type == 'Polygon':
            geom = MultiPolygon(geom)
        return geom
    except Exception:
        return None


def calculate_center(geom):
    """Calculate centroid of geometry."""
    if geom:
        return geom.centroid
    return None
