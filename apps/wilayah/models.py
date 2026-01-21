from django.db import models


class Wilayah(models.Model):
    """Model untuk data wilayah administratif Indonesia."""
    kode = models.CharField(max_length=20, primary_key=True)
    nama = models.CharField(max_length=255)
    level = models.IntegerField()  # 1=Provinsi, 2=Kab/Kota, 3=Kecamatan, 4=Desa/Kelurahan
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True, related_name='children'
    )

    class Meta:
        db_table = 'wilayah'
        ordering = ['kode']

    def __str__(self):
        return f"{self.kode} - {self.nama}"


class WilayahDetail(models.Model):
    """Detail tambahan untuk provinsi dan kabupaten/kota."""
    wilayah = models.OneToOneField(
        Wilayah, on_delete=models.CASCADE, primary_key=True, related_name='detail'
    )
    dasar_hukum = models.TextField(blank=True, null=True)
    tanggal_pembentukan = models.DateField(blank=True, null=True)
    ibu_kota = models.CharField(max_length=255, blank=True, null=True)
    keterangan = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'wilayah_detail'


class WilayahPenduduk(models.Model):
    """Data jumlah penduduk per wilayah."""
    wilayah = models.OneToOneField(
        Wilayah, on_delete=models.CASCADE, primary_key=True, related_name='penduduk'
    )
    jumlah = models.BigIntegerField(default=0)
    pria = models.BigIntegerField(default=0)
    wanita = models.BigIntegerField(default=0)
    tahun = models.IntegerField(default=2023)

    class Meta:
        db_table = 'wilayah_penduduk'


class WilayahLuas(models.Model):
    """Data luas wilayah."""
    wilayah = models.OneToOneField(
        Wilayah, on_delete=models.CASCADE, primary_key=True, related_name='luas'
    )
    luas = models.DecimalField(max_digits=15, decimal_places=2, default=0)  # km2

    class Meta:
        db_table = 'wilayah_luas'


class WilayahPulau(models.Model):
    """Data pulau per wilayah."""
    wilayah = models.OneToOneField(
        Wilayah, on_delete=models.CASCADE, primary_key=True, related_name='pulau'
    )
    jumlah_pulau = models.IntegerField(default=0)
    pulau_bernama = models.IntegerField(default=0)
    pulau_tanpa_nama = models.IntegerField(default=0)

    class Meta:
        db_table = 'wilayah_pulau'


class WilayahLogo(models.Model):
    """Logo/lambang provinsi."""
    wilayah = models.OneToOneField(
        Wilayah, on_delete=models.CASCADE, primary_key=True, related_name='logo'
    )
    image = models.ImageField(upload_to='logos/', blank=True, null=True)

    class Meta:
        db_table = 'wilayah_logo'
