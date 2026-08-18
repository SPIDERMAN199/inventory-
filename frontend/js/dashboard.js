// Dashboard Data Initialization & Chart.js Visualizations

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.endsWith('dashboard.html') || window.location.pathname.endsWith('/')) {
        loadDashboardData();
    }
});

let categoryChartInstance = null;
let movementChartInstance = null;
let warehouseChartInstance = null;

async function loadDashboardData() {
    try {
        await Promise.all([
            fetchSummaryKPIs(),
            fetchCategoryChart(),
            fetchStockMovementChart(),
            fetchWarehouseChart(),
            fetchLowStockTable()
        ]);
    } catch (err) {
        console.error('Error loading dashboard data:', err);
    }
}

async function fetchSummaryKPIs() {
    const summary = await ApiClient.get('/dashboard/summary');
    document.getElementById('kpi-total-products').textContent = summary.total_products;
    document.getElementById('kpi-total-suppliers').textContent = summary.total_suppliers;
    document.getElementById('kpi-total-warehouses').textContent = summary.total_warehouses;
    document.getElementById('kpi-total-units').textContent = summary.total_inventory_units.toLocaleString();
    document.getElementById('kpi-low-stock').textContent = summary.low_stock_count;
    document.getElementById('kpi-out-of-stock').textContent = summary.out_of_stock_count;
    document.getElementById('kpi-today-tx').textContent = summary.today_transactions_count;
}

async function fetchCategoryChart() {
    const data = await ApiClient.get('/dashboard/inventory-by-category');
    const ctx = document.getElementById('categoryChart').getContext('2d');

    const labels = data.map(d => d.category_name);
    const values = data.map(d => d.total_stock);

    if (categoryChartInstance) categoryChartInstance.destroy();

    categoryChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#06b6d4', '#ec4899'],
                borderWidth: 2,
                borderColor: '#1e293b'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                    labels: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 12 } }
                }
            }
        }
    });
}

async function fetchStockMovementChart() {
    const data = await ApiClient.get('/dashboard/stock-movement?days=7');
    const ctx = document.getElementById('movementChart').getContext('2d');

    const labels = data.map(d => d.date);
    const stockIn = data.map(d => d.stock_in);
    const stockOut = data.map(d => d.stock_out);

    if (movementChartInstance) movementChartInstance.destroy();

    movementChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Stock In',
                    data: stockIn,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: true,
                    tension: 0.3
                },
                {
                    label: 'Stock Out',
                    data: stockOut,
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    fill: true,
                    tension: 0.3
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } },
                y: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } }
            },
            plugins: {
                legend: { labels: { color: '#94a3b8' } }
            }
        }
    });
}

async function fetchWarehouseChart() {
    const data = await ApiClient.get('/dashboard/warehouse-statistics');
    const ctx = document.getElementById('warehouseChart').getContext('2d');

    const labels = data.map(d => d.warehouse_name);
    const stock = data.map(d => d.total_stock);

    if (warehouseChartInstance) warehouseChartInstance.destroy();

    warehouseChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Total Stock Units',
                data: stock,
                backgroundColor: '#3b82f6',
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { color: '#94a3b8' }, grid: { color: 'none' } },
                y: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}

async function fetchLowStockTable() {
    const items = await ApiClient.get('/dashboard/low-stock');
    const tbody = document.getElementById('low-stock-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (items.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="empty-state">
                    <i class="fas fa-check-circle empty-icon" style="color: var(--success);"></i>
                    <p>All stock levels are healthy!</p>
                </td>
            </tr>
        `;
        return;
    }

    items.forEach(item => {
        const badgeClass = item.stock_status === 'OUT_OF_STOCK' ? 'badge-danger' : 'badge-warning';
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${item.product_name}</strong><br><small style="color:var(--text-dim);">${item.product_sku}</small></td>
            <td>${item.warehouse_name}</td>
            <td><strong style="color: ${item.stock_status === 'OUT_OF_STOCK' ? 'var(--danger)' : 'var(--warning)'}">${item.available_quantity}</strong></td>
            <td>${item.reorder_level}</td>
            <td><span class="badge ${badgeClass}">${item.stock_status.replace('_', ' ')}</span></td>
        `;
        tbody.appendChild(tr);
    });
}
