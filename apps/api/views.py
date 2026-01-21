from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from apps.wilayah.models import Wilayah, WilayahPulau
from apps.boundaries.models import WilayahBoundary
from apps.postal.models import WilayahKodepos
from .serializers import (
    WilayahSerializer, WilayahListSerializer, WilayahBoundarySerializer
)


class WilayahViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet untuk data wilayah."""
    queryset = Wilayah.objects.select_related(
        'parent', 'detail', 'penduduk', 'luas', 'pulau', 'logo', 'kodepos'
    )
    lookup_field = 'kode'
    lookup_value_regex = r'[\d.]+'  # Allow dots in kode

    def get_serializer_class(self):
        if self.action == 'list':
            return WilayahListSerializer
        return WilayahSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        level = self.request.query_params.get('level')
        parent = self.request.query_params.get('parent')

        if level:
            qs = qs.filter(level=level)
        if parent:
            qs = qs.filter(parent_id=parent)
        return qs

    @action(detail=False, methods=['get'])
    def provinsi(self, request):
        """Get all provinsi (level 1)."""
        qs = self.queryset.filter(level=1)
        serializer = WilayahListSerializer(qs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def cascade(self, request):
        """Get children of a wilayah for cascading dropdown."""
        parent = request.query_params.get('parent')
        if parent:
            qs = self.queryset.filter(parent_id=parent)
        else:
            qs = self.queryset.filter(level=1)
        serializer = WilayahListSerializer(qs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search wilayah by name or kode."""
        q = request.query_params.get('q', '')
        if len(q) < 2:
            return Response([])
        qs = self.queryset.filter(
            Q(nama__icontains=q) | Q(kode__icontains=q)
        )[:20]
        serializer = WilayahListSerializer(qs, many=True)
        return Response(serializer.data)


class BoundaryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet untuk data boundary/polygon."""
    queryset = WilayahBoundary.objects.select_related('wilayah')
    serializer_class = WilayahBoundarySerializer
    lookup_field = 'wilayah_id'
    lookup_value_regex = r'[\d.]+'  # Allow dots in kode

    @action(detail=True, methods=['get'])
    def geojson(self, request, wilayah_id=None):
        """Get GeoJSON for a specific wilayah."""
        try:
            boundary = self.queryset.get(wilayah_id=wilayah_id)
            if boundary.geom:
                return Response({
                    'type': 'Feature',
                    'properties': {
                        'kode': boundary.wilayah.kode,
                        'nama': boundary.wilayah.nama,
                    },
                    'geometry': boundary.geom.geojson
                })
            return Response({'error': 'No geometry'}, status=404)
        except WilayahBoundary.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)


class PulauViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet untuk data pulau."""
    queryset = WilayahPulau.objects.select_related('wilayah')
    lookup_field = 'wilayah_id'
    lookup_value_regex = r'[\d.]+'  # Allow dots in kode

    def list(self, request):
        qs = self.queryset.all()
        data = [
            {
                'kode': p.wilayah.kode,
                'nama': p.wilayah.nama,
                'jumlah_pulau': p.jumlah_pulau,
                'pulau_bernama': p.pulau_bernama,
                'pulau_tanpa_nama': p.pulau_tanpa_nama,
            }
            for p in qs
        ]
        return Response(data)
