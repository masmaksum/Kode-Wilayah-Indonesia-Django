#!/usr/bin/env bash
#
# Setup Script untuk Wilayah Indonesia Django Project
#
# Usage:
#   ./setup.sh              # Jalankan semua langkah
#   ./setup.sh [step]       # Jalankan langkah tertentu
#   ./setup.sh help         # Tampilkan bantuan

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PARENT_DIR="$(dirname "$PROJECT_DIR")"
VENV_DIR="$PROJECT_DIR/venv"
BACKUP_DIR="$PROJECT_DIR/db"
BACKUP_FILE="$BACKUP_DIR/wilayah_indonesia_backup.sql"

# Database config
DB_NAME="${DB_NAME:-wilayah_indonesia}"
DB_USER="${DB_USER:-postgres}"
DB_PASSWORD="${DB_PASSWORD:-postgres}"
DB_HOST="${DB_HOST:-localhost}"
DB_PORT="${DB_PORT:-5432}"

# Data source directories
KODE_WILAYAH_DIR="$PARENT_DIR/kode-wilayah-2025"
BOUNDARIES_DIR="$PARENT_DIR/wilayah_boundaries-2025"
KODEPOS_DIR="$PARENT_DIR/wilayah_kodepos-2025"
LOGO_DIR="$PARENT_DIR/wilayah_logo-2025"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_header() { echo -e "\n${BLUE}=== $1 ===${NC}\n"; }
print_success() { echo -e "${GREEN}[OK]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }
print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }

activate_venv() {
    if [ -d "$VENV_DIR" ]; then
        source "$VENV_DIR/bin/activate"
    else
        print_error "Virtual environment not found. Run: $0 venv"
        exit 1
    fi
}

join_chunks() {
    CHUNK_PREFIX="$BACKUP_DIR/backup_chunk_"
    if [ ! -f "$BACKUP_FILE" ]; then
        CHUNKS=$(ls ${CHUNK_PREFIX}* 2>/dev/null | wc -l)
        if [ "$CHUNKS" -gt 0 ]; then
            print_info "Joining $CHUNKS backup chunks..."
            cat ${CHUNK_PREFIX}* > "$BACKUP_FILE"
            print_success "Chunks joined"
        fi
    fi
}

install_deps() {
    print_header "Installing System Dependencies"
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$ID
    else
        print_error "Cannot detect OS"
        exit 1
    fi

    case $OS in
        ubuntu|debian)
            sudo apt update
            sudo apt install -y python3 python3-pip python3-venv python3-dev
            sudo apt install -y postgresql postgresql-contrib postgis postgresql-14-postgis-3
            sudo apt install -y gdal-bin libgdal-dev libgeos-dev libproj-dev libpq-dev
            ;;
        *)
            print_warning "Unknown OS. Install manually: Python 3.10+, PostgreSQL 14+, PostGIS 3+"
            ;;
    esac
    print_success "Dependencies installed"
}

setup_venv() {
    print_header "Setting Up Virtual Environment"
    cd "$PROJECT_DIR"

    if [ -d "$VENV_DIR" ]; then
        print_warning "Virtual environment exists"
    else
        python3 -m venv "$VENV_DIR"
    fi

    activate_venv
    pip install --upgrade pip setuptools wheel
    pip install -r requirements.txt

    if [ ! -f "$PROJECT_DIR/.env" ]; then
        cat > "$PROJECT_DIR/.env" << EOF
DJANGO_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=$DB_NAME
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD
DB_HOST=$DB_HOST
DB_PORT=$DB_PORT
EOF
        print_success ".env created"
    fi
    print_success "Virtual environment ready"
}

setup_db() {
    print_header "Setting Up Database"
    if ! sudo systemctl is-active --quiet postgresql; then
        sudo systemctl start postgresql
        sudo systemctl enable postgresql
    fi

    if sudo -u postgres psql -lqt | cut -d \| -f 1 | grep -qw "$DB_NAME"; then
        print_warning "Database exists"
        read -p "Drop and recreate? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            sudo -u postgres dropdb "$DB_NAME"
        else
            return
        fi
    fi

    sudo -u postgres createdb "$DB_NAME"
    sudo -u postgres psql -d "$DB_NAME" -c "CREATE EXTENSION IF NOT EXISTS postgis;"
    sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD '$DB_PASSWORD';"
    print_success "Database ready"
}

run_migrate() {
    print_header "Running Migrations"
    cd "$PROJECT_DIR"
    activate_venv
    python manage.py makemigrations wilayah boundaries postal
    python manage.py migrate
    print_success "Migrations complete"
}

import_data() {
    print_header "Importing Data"
    cd "$PROJECT_DIR"
    activate_venv

    python manage.py import_wilayah "$KODE_WILAYAH_DIR/db/wilayah.sql"
    python manage.py import_detail "$KODE_WILAYAH_DIR/db/wilayah_level_1_2.sql"
    python manage.py import_penduduk "$KODE_WILAYAH_DIR/db/wilayah_penduduk.sql"
    python manage.py import_luas "$KODE_WILAYAH_DIR/db/wilayah_luas.sql"
    python manage.py import_pulau "$KODE_WILAYAH_DIR/db/wilayah_pulau.sql"
    python manage.py import_boundaries "$BOUNDARIES_DIR/db/"
    python manage.py import_kodepos "$KODEPOS_DIR/db/wilayah_kodepos.sql"
    python manage.py import_logos "$LOGO_DIR/prov/img/"

    print_success "Import complete"
}

backup_db() {
    print_header "Backup Database"
    mkdir -p "$BACKUP_DIR"
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_PATH="$BACKUP_DIR/wilayah_indonesia_backup_${TIMESTAMP}.sql"

    PGPASSWORD="$DB_PASSWORD" pg_dump -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" "$DB_NAME" > "$BACKUP_PATH"
    ln -sf "$(basename $BACKUP_PATH)" "$BACKUP_FILE"
    print_success "Backup: $BACKUP_PATH"
}

restore_db() {
    print_header "Restore Database"
    join_chunks

    RESTORE_FILE="${2:-$BACKUP_FILE}"
    if [ ! -f "$RESTORE_FILE" ]; then
        print_error "Backup not found: $RESTORE_FILE"
        exit 1
    fi

    print_warning "This will DROP database '$DB_NAME'"
    read -p "Continue? (y/N): " -n 1 -r
    echo
    [[ ! $REPLY =~ ^[Yy]$ ]] && exit 0

    sudo -u postgres dropdb --if-exists "$DB_NAME"
    sudo -u postgres createdb "$DB_NAME"
    sudo -u postgres psql -d "$DB_NAME" -c "CREATE EXTENSION IF NOT EXISTS postgis;" > /dev/null
    sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD '$DB_PASSWORD';" > /dev/null

    PGPASSWORD="$DB_PASSWORD" psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" -q < "$RESTORE_FILE"
    print_success "Restore complete"
}

quick_setup() {
    print_header "Quick Setup"
    join_chunks
    [ ! -f "$BACKUP_FILE" ] && print_error "Backup not found" && exit 1

    install_deps
    setup_venv
    restore_db
    create_superuser
    print_success "Quick setup complete! Run: $0 run"
}

create_superuser() {
    print_header "Create Superuser"
    cd "$PROJECT_DIR"
    activate_venv
    python manage.py createsuperuser
}

run_server() {
    print_header "Running Server"
    cd "$PROJECT_DIR"
    activate_venv

    BIND="127.0.0.1"
    [[ "${2:-}" == "--public" ]] && BIND="0.0.0.0"

    echo -e "Access: ${GREEN}http://localhost:8000/${NC}"
    python manage.py runserver "${BIND}:8000"
}

show_help() {
    echo "Wilayah Indonesia Setup Script"
    echo ""
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  (none)      Full setup from source"
    echo "  quicksetup  Quick setup from backup"
    echo "  deps        Install dependencies"
    echo "  venv        Setup virtual environment"
    echo "  db          Setup database"
    echo "  migrate     Run migrations"
    echo "  import      Import data from source"
    echo "  backup      Backup database"
    echo "  restore     Restore from backup"
    echo "  superuser   Create admin user"
    echo "  run         Run dev server"
    echo "  help        Show this help"
}

cd "$PROJECT_DIR"

case "${1:-}" in
    deps) install_deps ;;
    venv) setup_venv ;;
    db) setup_db ;;
    migrate) run_migrate ;;
    import) import_data ;;
    backup) backup_db ;;
    restore) restore_db "$@" ;;
    quicksetup|quick) quick_setup ;;
    superuser) create_superuser ;;
    run) run_server "$@" ;;
    help|--help|-h) show_help ;;
    "") install_deps; setup_venv; setup_db; run_migrate; import_data; create_superuser; run_server ;;
    *) print_error "Unknown: $1"; show_help; exit 1 ;;
esac
