# Wilayah Indonesia

Aplikasi Django untuk data wilayah administratif Indonesia lengkap dengan:
- Data hierarki wilayah (Provinsi, Kabupaten/Kota, Kecamatan, Desa/Kelurahan)
- Data geografis (boundary/polygon) dengan PostGIS
- Data kode pos
- Data penduduk dan luas wilayah
- Logo provinsi
- REST API
- Peta interaktif dengan Leaflet.js

## Fitur

- 91.000+ data wilayah dari provinsi hingga desa
- Geographic boundaries dengan PostGIS
- Cascading dropdown untuk pemilihan wilayah
- Peta interaktif menampilkan polygon wilayah
- REST API dengan endpoint lengkap
- Admin panel Django

## Tech Stack

- Python 3.10+
- Django 4.2+
- Django REST Framework
- PostgreSQL + PostGIS
- Leaflet.js

## Quick Start

```bash
# Clone repository
git clone https://github.com/masmaksum/Kode-Wilayah-Indonesia-Django.git
cd Kode-Wilayah-Indonesia-Django

# Quick setup (dari backup database)
./setup.sh quicksetup

# Jalankan server
./setup.sh run
```

Akses aplikasi di http://localhost:8000

## Setup Manual

```bash
# 1. Install dependencies
./setup.sh deps

# 2. Setup virtual environment
./setup.sh venv

# 3. Setup database
./setup.sh db

# 4. Run migrations
./setup.sh migrate

# 5. Restore dari backup ATAU import dari source
./setup.sh restore  # Dari backup (cepat)
# ATAU
./setup.sh import   # Dari source files (lambat)

# 6. Create admin user
./setup.sh superuser

# 7. Run server
./setup.sh run
```

## API Endpoints

| Endpoint | Deskripsi |
|----------|-----------|
| `GET /api/wilayah/` | List semua wilayah |
| `GET /api/wilayah/{kode}/` | Detail wilayah |
| `GET /api/wilayah/provinsi/` | List provinsi |
| `GET /api/wilayah/cascade/?parent={kode}` | Children wilayah |
| `GET /api/wilayah/search/?q={query}` | Search wilayah |
| `GET /api/boundary/{kode}/geojson/` | GeoJSON boundary |
| `GET /api/pulau/` | Data pulau |

## Struktur Database

| Tabel | Deskripsi |
|-------|-----------|
| `wilayah` | Data hierarki wilayah |
| `wilayah_detail` | Detail provinsi/kabupaten |
| `wilayah_penduduk` | Jumlah penduduk |
| `wilayah_luas` | Luas wilayah (km²) |
| `wilayah_pulau` | Jumlah pulau |
| `wilayah_logo` | Logo provinsi |
| `wilayah_boundary` | Polygon geografis |
| `wilayah_kodepos` | Kode pos |

## Environment Variables

Copy `.env.example` ke `.env` dan sesuaikan:

```
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=wilayah_indonesia
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

## License

MIT
