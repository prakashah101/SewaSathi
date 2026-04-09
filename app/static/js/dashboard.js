/* ========================================
   SewaSathi – Dashboard Logic
   ======================================== */

// --- Customer Dashboard ---
async function loadCustomerDashboard() {
    if (!isLoggedIn()) { window.location.href = '/login'; return; }
    const user = getUser();
    const nameEl = document.getElementById('userName');
    if (nameEl) nameEl.textContent = user.name;

    const result = await api('/bookings/my');
    if (!result.success) {
        showToast('Failed to load bookings', 'error');
        return;
    }
    const bookings = result.data;

    // Stats
    const setEl = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    setEl('totalBookings', bookings.length);
    setEl('pendingBookings', bookings.filter(b => b.status === 'pending').length);
    setEl('completedBookings', bookings.filter(b => b.status === 'completed').length);
    setEl('confirmedBookings', bookings.filter(b => b.status === 'confirmed').length);

    // Bookings list
    const list = document.getElementById('bookingsList');
    if (!list) return;
    if (!bookings.length) {
        list.innerHTML = '<div class="no-data"><i class="fas fa-calendar-times"></i><p>No bookings yet</p><p style="font-size:0.85rem"><a href="/services">Browse services</a> to get started</p></div>';
        return;
    }
    list.innerHTML = bookings.map(b => `
        <div class="booking-item">
            <div class="booking-info">
                <h4>${b.service_name || 'Service'}</h4>
                <p><i class="fas fa-user"></i> ${b.worker_name} &nbsp; <i class="fas fa-calendar"></i> ${b.booking_date} &nbsp; <i class="fas fa-clock"></i> ${b.time_slot || 'Flexible'}</p>
                <p><i class="fas fa-map-marker-alt"></i> ${b.location || 'N/A'} &nbsp; <i class="fas fa-rupee-sign"></i> रू${b.amount}</p>
            </div>
            <div class="booking-meta">
                <span class="badge badge-${b.status}">${b.status}</span>
                ${b.status === 'pending' ? `<button class="btn btn-danger btn-sm" onclick="cancelBooking(${b.id})"><i class="fas fa-times"></i></button>` : ''}
            </div>
        </div>
    `).join('');
}

async function cancelBooking(id) {
    if (!confirm('Cancel this booking?')) return;
    const result = await api(`/bookings/${id}/status`, {
        method: 'PUT',
        body: JSON.stringify({ status: 'cancelled' })
    });
    if (result.success) {
        showToast('Booking cancelled', 'success');
        loadCustomerDashboard();
    } else {
        showToast(result.message || 'Failed to cancel', 'error');
    }
}

// --- Worker Dashboard ---
let allMessages = [];
let currentMsgFilter = 'all';

async function loadWorkerDashboard() {
    if (!isLoggedIn()) { window.location.href = '/login'; return; }
    const user = getUser();
    if (user.role !== 'worker') { window.location.href = '/dashboard'; return; }
    const nameEl = document.getElementById('workerName');
    if (nameEl) nameEl.textContent = user.name;

    // Load bookings for stats
    const bookingsResult = await api('/bookings/my');
    if (bookingsResult.success) {
        const bookings = bookingsResult.data;
        const setEl = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
        setEl('totalRequests', bookings.length);
        setEl('pendingRequests', bookings.filter(b => b.status === 'pending').length);
        setEl('completedJobs', bookings.filter(b => b.status === 'completed').length);
        const earnings = bookings.filter(b => b.status === 'completed').reduce((sum, b) => sum + (b.amount || 0), 0);
        setEl('totalEarnings', `रू${earnings.toLocaleString()}`);
    }

    // Load messages
    const msgResult = await api('/bookings/messages');
    if (msgResult.success) {
        allMessages = msgResult.data;
        displayMessages();
    }
}

function filterMessages(filter) {
    currentMsgFilter = filter;
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.filter === filter) btn.classList.add('active');
    });
    displayMessages();
}

function displayMessages() {
    const container = document.getElementById('messagesList');
    if (!container) return;

    let filtered = allMessages;
    if (currentMsgFilter !== 'all') {
        filtered = allMessages.filter(m => m.booking && m.booking.status === currentMsgFilter);
    }

    if (!filtered.length) {
        container.innerHTML = `<div class="no-data"><i class="fas fa-inbox"></i><p>No ${currentMsgFilter !== 'all' ? currentMsgFilter : ''} messages</p></div>`;
        return;
    }

    container.innerHTML = filtered.map(msg => {
        const b = msg.booking || {};
        return `
        <div class="message-card ${!msg.is_read ? 'unread' : ''}">
            <div class="message-header">
                <div class="customer-info">
                    <div class="customer-avatar">${(b.customer_name || 'C').charAt(0)}</div>
                    <div>
                        <strong>${b.customer_name || 'Customer'}</strong>
                        <div style="font-size:0.8rem;color:var(--text-muted)">${msg.content}</div>
                    </div>
                </div>
                <span class="message-time">${formatDateTime(msg.created_at)}</span>
            </div>
            <div class="booking-details">
                <h4 style="margin-bottom:12px;font-family:var(--font-display)">Booking Details</h4>
                <div class="detail-grid">
                    <div><span class="detail-label">Service</span><div class="detail-value">${b.service_name || 'N/A'}</div></div>
                    <div><span class="detail-label">Date</span><div class="detail-value">${b.booking_date || 'N/A'}</div></div>
                    <div><span class="detail-label">Time</span><div class="detail-value">${b.time_slot || 'Flexible'}</div></div>
                    <div><span class="detail-label">Location</span><div class="detail-value">${b.location || 'N/A'}</div></div>
                    <div><span class="detail-label">Amount</span><div class="detail-value amount">रू${b.amount || 0}</div></div>
                    <div><span class="detail-label">Contact</span><div class="detail-value">${b.customer_phone || 'N/A'}</div></div>
                </div>
                ${b.description ? `<div style="margin-top:12px"><span class="detail-label">Description</span><p style="margin-top:4px;color:var(--text-secondary)">${b.description}</p></div>` : ''}
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-top:16px">
                <span class="badge badge-${b.status}">${b.status || 'pending'}</span>
                <div class="message-actions" style="margin:0">
                    ${b.status === 'pending' ? `
                        <button class="btn btn-success btn-sm" onclick="updateStatus(${b.id},'confirmed')"><i class="fas fa-check"></i> Accept</button>
                        <button class="btn btn-danger btn-sm" onclick="updateStatus(${b.id},'rejected')"><i class="fas fa-times"></i> Decline</button>
                    ` : ''}
                    ${b.status === 'confirmed' ? `
                        <button class="btn btn-primary btn-sm" onclick="updateStatus(${b.id},'in-progress')"><i class="fas fa-play"></i> Start</button>
                    ` : ''}
                    ${b.status === 'in-progress' ? `
                        <button class="btn btn-success btn-sm" onclick="updateStatus(${b.id},'completed')"><i class="fas fa-check-double"></i> Complete</button>
                    ` : ''}
                </div>
            </div>
        </div>
        `;
    }).join('');
}

async function updateStatus(bookingId, status) {
    if (!confirm(`${status === 'rejected' ? 'Decline' : status.charAt(0).toUpperCase() + status.slice(1)} this booking?`)) return;
    const result = await api(`/bookings/${bookingId}/status`, {
        method: 'PUT',
        body: JSON.stringify({ status })
    });
    if (result.success) {
        showToast(`Booking ${status}!`, 'success');
        loadWorkerDashboard();
    } else {
        showToast(result.message || 'Update failed', 'error');
    }
}
