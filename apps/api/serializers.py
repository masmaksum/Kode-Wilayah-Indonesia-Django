from rest_framework import serializers
from apps.wilayah.models import Wilayah, WilayahDetail, WilayahPenduduk, WilayahLuas, WilayahPulau, WilayahLogo
from apps.boundaries.models import WilayahBoundary
from apps.postal.models import WilayahKodepos


class WilayahDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = WilayahDetail
        fields = ['dasar_hukum', 'tanggal_pembentukan', 'ibu_kota', 'keterangan']


class WilayahPendudukSerializer(serializers.ModelSerializer):
    class Meta:
        model = WilayahPenduduk
        fields = ['jumlah', 'pria', 'wanita', 'tahun']


class WilayahLuasSerializer(serializers.ModelSerializer):
    class Meta:
        model = WilayahLuas
        fields = ['luas']


class WilayahPulauSerializer(serializers.ModelSerializer):
    class Meta:
        model = WilayahPulau
        fields = ['jumlah_pulau', 'pulau_bernama', 'pulau_tanpa_nama']


class WilayahLogoSerializer(serializers.ModelSerializer):
    class Meta:
        model = WilayahLogo
        fields = ['image']


class WilayahKodeposSerializer(serializers.ModelSerializer):
    class Meta:
        model = WilayahKodepos
        fields = ['kodepos']


class WilayahBoundarySerializer(serializers.ModelSerializer):
    geom = serializers.SerializerMethodField()
    center = serializers.SerializerMethodField()

    class Meta:
        model = WilayahBoundary
        fields = ['geom', 'center']

    def get_geom(self, obj):
        if obj.geom:
            return obj.geom.geojson
        return None

    def get_center(self, obj):
        if obj.center:
            return {'lat': obj.center.y, 'lng': obj.center.x}
        return None


class WilayahListSerializer(serializers.ModelSerializer):
    """Serializer ringkas untuk list."""
    class Meta:
        model = Wilayah
        fields = ['kode', 'nama', 'level']


class WilayahSerializer(serializers.ModelSerializer):
    """Serializer lengkap dengan nested relations."""
    detail = WilayahDetailSerializer(read_only=True)
    penduduk = WilayahPendudukSerializer(read_only=True)
    luas = WilayahLuasSerializer(read_only=True)
    pulau = WilayahPulauSerializer(read_only=True)
    logo = WilayahLogoSerializer(read_only=True)
    kodepos = WilayahKodeposSerializer(read_only=True)
    parent_nama = serializers.CharField(source='parent.nama', read_only=True, allow_null=True)

    class Meta:
        model = Wilayah
        fields = ['kode', 'nama', 'level', 'parent', 'parent_nama',
                  'detail', 'penduduk', 'luas', 'pulau', 'logo', 'kodepos']


class WilayahCascadeSerializer(serializers.ModelSerializer):
    """Serializer untuk cascading dropdown."""
    children = serializers.SerializerMethodField()

    class Meta:
        model = Wilayah
        fields = ['kode', 'nama', 'level', 'children']

    def get_children(self, obj):
        children = obj.children.all()[:10]  # Limit for performance
        return WilayahListSerializer(children, many=True).data
