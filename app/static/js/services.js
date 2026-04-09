/* ========================================
   SewaSathi – Services Page Logic
   ======================================== */

let currentCategory = 'all';
let allWorkers = [];
let allServices = [];

async function loadCategories() {
    const result = await api('/categories');
    if (!result.success) return;
    const grid = document.getElementById('categoryPills');
    if (!grid) return;
    grid.innerHTML = `<button class="category-pill active" onclick="selectCategory('all')"><i class="fas fa-th-large"></i> All</button>` +
        result.data.map(cat => `
            <button class="category-pill" onclick="selectCategory('${cat.id}')">
                <i class="${cat.icon}"></i> ${cat.name} <span style="opacity:0.6;font-size:0.78rem">(${cat.count})</span>
            </button>
        `).join('');
}

function selectCategory(catId) {
    currentCategory = catId;
    document.querySelectorAll('.category-pill').forEach(p => p.classList.remove('active'));
    event.currentTarget.classList.add('active');
    loadWorkers();
}

async function loadWorkers() {
    const grid = document.getElementById('workersGrid');
    if (!grid) return;
    grid.innerHTML = '<div class="loading-spinner"><i class="fas fa-circle-notch"></i><p>Loading professionals...</p></div>';

    let endpoint = '/workers?sort=' + (document.getElementById('sortFilter')?.value || 'rating');
    if (currentCategory !== 'all') endpoint += '&category=' + currentCategory;
    const cityVal = document.getElementById('cityFilter')?.value;
    if (cityVal) endpoint += '&city=' + cityVal;

    const result = await api(endpoint);
    if (!result.success) {
        grid.innerHTML = '<div class="no-data"><i class="fas fa-exclamation-triangle"></i><p>Failed to load workers</p></div>';
        return;
    }
    allWorkers = result.data;
    displayWorkers(allWorkers);
}

function displayWorkers(workers) {
    const grid = document.getElementById('workersGrid');
    if (!workers.length) {
        grid.innerHTML = '<div class="no-data"><i class="fas fa-user-slash"></i><p>No professionals found</p><p style="font-size:0.85rem">Try a different category or city</p></div>';
        return;
    }
    grid.innerHTML = workers.map(w => `
        <div class="worker-card animate-on-scroll visible">
            <div class="worker-verified"><i class="fas fa-check-circle"></i> Verified</div>
            <div class="worker-avatar">${w.name.charAt(0)}</div>
            <div class="worker-info">
                <h3>${w.name}</h3>
                <div class="worker-id">ID: SW${String(w.id).padStart(4,'0')}</div>
                <div class="worker-city"><i class="fas fa-map-marker-alt"></i> ${w.city}</div>
                <div class="worker-rating">${getRatingStars(w.rating)} <span>(${w.completed_jobs} jobs)</span></div>
                <div class="worker-skills">${(w.skills||[]).map(s => `<span class="skill-tag">${s}</span>`).join('')}</div>
            </div>
            <div class="worker-stats">
                <div class="stat-item"><div class="stat-value">रू${w.hourly_rate}</div><div class="stat-label">Rate/hr</div></div>
                <div class="stat-item"><div class="stat-value">${w.completed_jobs}+</div><div class="stat-label">Jobs</div></div>
                <div class="stat-item"><div class="stat-value">${w.experience}yr</div><div class="stat-label">Exp</div></div>
            </div>
            <div class="worker-actions">
                <button class="btn btn-secondary btn-sm" onclick="viewWorker(${w.id})"><i class="fas fa-user"></i> Profile</button>
                <button class="btn btn-primary btn-sm" onclick="openBookingModal(${w.id})"><i class="fas fa-calendar-check"></i> Book Now</button>
            </div>
        </div>
    `).join('');
}

async function loadCities() {
    const result = await api('/cities');
    if (!result.success) return;
    const filter = document.getElementById('cityFilter');
    if (!filter) return;
    filter.innerHTML = '<option value="">All Cities</option>' +
        result.data.map(c => `<option value="${c}">${c}</option>`).join('');
}

async function loadServices() {
    const result = await api('/services');
    if (result.success) allServices = result.data;
}

function filterWorkers() { loadWorkers(); }

function viewWorker(id) {
    const w = allWorkers.find(x => x.id === id);
    if (!w) return;
    showToast(`${w.name} - ${w.bio || 'Professional service provider'}`, 'info');
}

// --- Booking Modal ---
function openBookingModal(workerId) {
    if (!isLoggedIn()) {
        showToast('Please login to book a service', 'error');
        setTimeout(() => window.location.href = '/login', 1500);
        return;
    }
    const worker = allWorkers.find(w => w.id === workerId);
    if (!worker) return;

    // Get services for this category
    const catServices = allServices.filter(s => s.category === worker.category);
    const today = new Date().toISOString().split('T')[0];

    const modal = document.getElementById('bookingModal');
    document.getElementById('modalWorkerName').textContent = worker.name;
    document.getElementById('modalWorkerId').value = workerId;

    const serviceSelect = document.getElementById('modalService');
    serviceSelect.innerHTML = catServices.map(s =>
        `<option value="${s.id}" data-price="${s.base_price}">${s.name} - रू${s.base_price}</option>`
    ).join('');
    if (!catServices.length) {
        serviceSelect.innerHTML = '<option value="">No services available</option>';
    }

    document.getElementById('modalDate').min = today;
    document.getElementById('modalDate').value = today;
    document.getElementById('modalAmount').value = catServices[0]?.base_price || worker.hourly_rate;

    serviceSelect.addEventListener('change', () => {
        const opt = serviceSelect.selectedOptions[0];
        if (opt) document.getElementById('modalAmount').value = opt.dataset.price;
    });

    modal.classList.add('open');
}

function closeBookingModal() {
    document.getElementById('bookingModal')?.classList.remove('open');
}

async function submitBooking(e) {
    e.preventDefault();
    const form = e.target;
    const btn = form.querySelector('.auth-btn');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Booking...';
    btn.disabled = true;

    const data = {
        worker_id: parseInt(document.getElementById('modalWorkerId').value),
        service_id: parseInt(document.getElementById('modalService').value),
        booking_date: document.getElementById('modalDate').value,
        time_slot: document.getElementById('modalTime').value,
        amount: parseFloat(document.getElementById('modalAmount').value),
        description: document.getElementById('modalDesc').value,
        location: document.getElementById('modalLocation').value,
    };

    const result = await api('/bookings', { method: 'POST', body: JSON.stringify(data) });

    if (result.success) {
        showToast('Booking request sent successfully!', 'success');
        closeBookingModal();
        setTimeout(() => window.location.href = '/dashboard', 1500);
    } else {
        showToast(result.message || 'Booking failed', 'error');
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

// --- Init ---
document.addEventListener('DOMContentLoaded', () => {
    loadCategories();
    loadCities();
    loadServices();
    loadWorkers();
});
