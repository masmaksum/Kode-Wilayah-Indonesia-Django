// Wilayah Indonesia - Frontend JavaScript

const API_BASE = '/api';
let map, currentLayer;

// Initialize map
document.addEventListener('DOMContentLoaded', function() {
    map = L.map('map').setView([-2.5, 118], 5);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors'
    }).addTo(map);

    loadProvinsi();
    setupEventListeners();
});

// Load provinsi list
async function loadProvinsi() {
    try {
        const response = await fetch(`${API_BASE}/wilayah/provinsi/`);
        const data = await response.json();
        populateSelect('provinsi', data);
    } catch (error) {
        console.error('Error loading provinsi:', error);
    }
}

// Load children of a wilayah
async function loadChildren(parentKode, targetSelect) {
    try {
        const response = await fetch(`${API_BASE}/wilayah/cascade/?parent=${parentKode}`);
        const data = await response.json();
        populateSelect(targetSelect, data);
        document.getElementById(targetSelect).disabled = false;
    } catch (error) {
        console.error('Error loading children:', error);
    }
}

// Load wilayah detail
async function loadWilayahDetail(kode) {
    try {
        const response = await fetch(`${API_BASE}/wilayah/${kode}/`);
        const data = await response.json();
        updateInfoPanel(data);
        loadBoundary(kode);
    } catch (error) {
        console.error('Error loading detail:', error);
    }
}

// Load boundary polygon
async function loadBoundary(kode) {
    try {
        const response = await fetch(`${API_BASE}/boundary/${kode}/geojson/`);
        if (response.ok) {
            const geojson = await response.json();
            if (currentLayer) {
                map.removeLayer(currentLayer);
            }
            currentLayer = L.geoJSON(JSON.parse(geojson.geometry), {
                style: { color: '#3388ff', weight: 2, fillOpacity: 0.3 }
            }).addTo(map);
            map.fitBounds(currentLayer.getBounds());
        }
    } catch (error) {
        console.error('Error loading boundary:', error);
    }
}

// Populate select element
function populateSelect(selectId, data) {
    const select = document.getElementById(selectId);
    const defaultOption = select.options[0].text;
    select.innerHTML = `<option value="">${defaultOption}</option>`;
    data.forEach(item => {
        const option = document.createElement('option');
        option.value = item.kode;
        option.textContent = item.nama;
        select.appendChild(option);
    });
}

// Reset select and its children
function resetSelect(selectId) {
    const select = document.getElementById(selectId);
    select.innerHTML = `<option value="">-- Pilih ${select.previousElementSibling.textContent} --</option>`;
    select.disabled = true;
}

// Update info panel
function updateInfoPanel(data) {
    document.getElementById('info-nama').textContent = data.nama || '-';
    document.getElementById('info-kode').textContent = data.kode || '-';
    document.getElementById('info-ibukota').textContent = data.detail?.ibu_kota || '-';
    document.getElementById('info-penduduk').textContent = data.penduduk?.jumlah?.toLocaleString() || '-';
    document.getElementById('info-luas').textContent = data.luas?.luas || '-';
    document.getElementById('info-kodepos').textContent = data.kodepos?.kodepos || '-';
}

// Setup event listeners
function setupEventListeners() {
    document.getElementById('provinsi').addEventListener('change', function() {
        resetSelect('kabupaten');
        resetSelect('kecamatan');
        resetSelect('desa');
        if (this.value) {
            loadChildren(this.value, 'kabupaten');
            loadWilayahDetail(this.value);
        }
    });

    document.getElementById('kabupaten').addEventListener('change', function() {
        resetSelect('kecamatan');
        resetSelect('desa');
        if (this.value) {
            loadChildren(this.value, 'kecamatan');
            loadWilayahDetail(this.value);
        }
    });

    document.getElementById('kecamatan').addEventListener('change', function() {
        resetSelect('desa');
        if (this.value) {
            loadChildren(this.value, 'desa');
            loadWilayahDetail(this.value);
        }
    });

    document.getElementById('desa').addEventListener('change', function() {
        if (this.value) {
            loadWilayahDetail(this.value);
        }
    });
}
