// Low Stock & Out of Stock Alerts Module

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.endsWith('alerts.html')) {
        initAlertsPage();
    }
});

function initAlertsPage() {
    loadAlerts();
    document.getElementById('filter-alert-status')?.addEventListener('change', () => loadAlerts());
    document.getElementById('filter-alert-type')?.addEventListener('change', () => loadAlerts());
}

async function loadAlerts() {
    const status = document.getElementById('filter-alert-status')?.value || '';
    const alertType = document.getElementById('filter-alert-type')?.value || '';

    let url = '/alerts?';
    if (status) url += `&status=${status}`;
    if (alertType) url += `&alert_type=${alertType}`;

    try {
        const alerts = await ApiClient.get(url);
        renderAlertsTable(alerts);
    } catch (err) {
        console.error('Failed to load alerts:', err);
    }
}

function renderAlertsTable(alerts) {
    const tbody = document.getElementById('alerts-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (alerts.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    <i class="fas fa-bell-slash empty-icon"></i>
                    <p>No stock alerts found.</p>
                </td>
            </tr>
        `;
        return;
    }

    const currentUser = ApiClient.getUser();
    const canManage = currentUser && ['admin', 'manager'].includes(currentUser.role);

    alerts.forEach(a => {
        const badgeClass = a.alert_type === 'OUT_OF_STOCK' ? 'badge-danger' : 'badge-warning';
        const createdDate = new Date(a.created_at).toLocaleString();
        const resolvedDate = a.resolved_at ? new Date(a.resolved_at).toLocaleString() : '-';

        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${a.product_name}</strong><br><small style="color:var(--text-dim);">${a.product_sku}</small></td>
            <td>${a.warehouse_name}</td>
            <td><span class="badge ${badgeClass}">${a.alert_type.replace('_', ' ')}</span></td>
            <td>${a.message}</td>
            <td><small style="color:var(--text-dim);">${createdDate}</small></td>
            <td><span class="badge ${a.status === 'ACTIVE' ? 'badge-danger' : 'badge-success'}">${a.status}</span></td>
            <td>
                ${(a.status === 'ACTIVE' && canManage) ? `
                    <button class="btn btn-success btn-sm" onclick="resolveAlert(${a.id})"><i class="fas fa-check"></i> Resolve</button>
                ` : `<small style="color:var(--text-dim);">${a.status === 'RESOLVED' ? 'Resolved: ' + resolvedDate : 'Active'}</small>`}
            </td>
        `;
        tbody.appendChild(tr);
    });
}

async function resolveAlert(alertId) {
    try {
        await ApiClient.put(`/alerts/${alertId}/resolve`, {});
        ApiClient.showToast('Alert resolved successfully!', 'success');
        loadAlerts();
        if (typeof fetchAlertCount === 'function') fetchAlertCount();
    } catch (err) {
        console.error('Resolve alert error:', err);
    }
}
