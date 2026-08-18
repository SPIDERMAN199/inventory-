// Warehouses Management Module

let currentWarehouses = [];

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.endsWith('warehouses.html')) {
        initWarehousesPage();
    }
});

function initWarehousesPage() {
    loadWarehouses();
    document.getElementById('search-warehouses')?.addEventListener('input', () => loadWarehouses());
    document.getElementById('warehouse-form')?.addEventListener('submit', handleWarehouseSubmit);
}

async function loadWarehouses() {
    const search = document.getElementById('search-warehouses')?.value.trim() || '';
    let url = '/warehouses?';
    if (search) url += `&search=${encodeURIComponent(search)}`;

    try {
        currentWarehouses = await ApiClient.get(url);
        renderWarehousesTable(currentWarehouses);
    } catch (err) {
        console.error('Failed to load warehouses:', err);
    }
}

function renderWarehousesTable(warehouses) {
    const tbody = document.getElementById('warehouses-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (warehouses.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    <i class="fas fa-warehouse empty-icon"></i>
                    <p>No warehouses found.</p>
                </td>
            </tr>
        `;
        return;
    }

    const currentUser = ApiClient.getUser();
    const canManage = currentUser && ['admin', 'manager'].includes(currentUser.role);

    warehouses.forEach(w => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${w.name}</strong></td>
            <td>${w.location}</td>
            <td>${w.manager_name}</td>
            <td>${w.contact_number}</td>
            <td><span class="badge badge-info">${w.product_count} SKUs</span></td>
            <td><strong>${w.total_stock.toLocaleString()}</strong> units</td>
            <td>
                ${canManage ? `
                    <button class="btn btn-secondary btn-sm" onclick="openEditWarehouseModal(${w.id})"><i class="fas fa-edit"></i> Edit</button>
                    ${w.status === 'ACTIVE' ? `<button class="btn btn-danger btn-sm" onclick="deactivateWarehouse(${w.id})"><i class="fas fa-ban"></i></button>` : ''}
                ` : '<span style="color:var(--text-dim);">Read Only</span>'}
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function openAddWarehouseModal() {
    document.getElementById('modal-warehouse-title').textContent = 'Add Warehouse';
    document.getElementById('warehouse-id').value = '';
    document.getElementById('warehouse-name').value = '';
    document.getElementById('warehouse-location').value = '';
    document.getElementById('warehouse-manager').value = '';
    document.getElementById('warehouse-contact').value = '';

    document.getElementById('warehouse-modal').classList.add('active');
}

function openEditWarehouseModal(warehouseId) {
    const w = currentWarehouses.find(item => item.id === warehouseId);
    if (!w) return;

    document.getElementById('modal-warehouse-title').textContent = 'Edit Warehouse';
    document.getElementById('warehouse-id').value = w.id;
    document.getElementById('warehouse-name').value = w.name;
    document.getElementById('warehouse-location').value = w.location;
    document.getElementById('warehouse-manager').value = w.manager_name;
    document.getElementById('warehouse-contact').value = w.contact_number;

    document.getElementById('warehouse-modal').classList.add('active');
}

function closeWarehouseModal() {
    document.getElementById('warehouse-modal').classList.remove('active');
}

async function handleWarehouseSubmit(e) {
    e.preventDefault();

    const id = document.getElementById('warehouse-id').value;
    const name = document.getElementById('warehouse-name').value.trim();
    const location = document.getElementById('warehouse-location').value.trim();
    const manager_name = document.getElementById('warehouse-manager').value.trim();
    const contact_number = document.getElementById('warehouse-contact').value.trim();

    const payload = { name, location, manager_name, contact_number, status: 'ACTIVE' };

    try {
        if (id) {
            await ApiClient.put(`/warehouses/${id}`, payload);
            ApiClient.showToast('Warehouse updated successfully!', 'success');
        } else {
            await ApiClient.post('/warehouses', payload);
            ApiClient.showToast('Warehouse added successfully!', 'success');
        }
        closeWarehouseModal();
        loadWarehouses();
    } catch (err) {
        console.error('Warehouse submit error:', err);
    }
}

async function deactivateWarehouse(warehouseId) {
    if (!confirm('Are you sure you want to deactivate this warehouse?')) return;
    try {
        await ApiClient.delete(`/warehouses/${warehouseId}`);
        ApiClient.showToast('Warehouse deactivated', 'info');
        loadWarehouses();
    } catch (err) {
        console.error('Deactivate warehouse error:', err);
    }
}
