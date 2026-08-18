// Suppliers Management Module

let currentSuppliers = [];

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.endsWith('suppliers.html')) {
        initSuppliersPage();
    }
});

function initSuppliersPage() {
    loadSuppliers();

    document.getElementById('search-suppliers')?.addEventListener('input', () => loadSuppliers());
    document.getElementById('filter-supplier-status')?.addEventListener('change', () => loadSuppliers());
    document.getElementById('supplier-form')?.addEventListener('submit', handleSupplierSubmit);
}

async function loadSuppliers() {
    const search = document.getElementById('search-suppliers')?.value.trim() || '';
    const status = document.getElementById('filter-supplier-status')?.value || '';

    let url = '/suppliers?';
    if (search) url += `&search=${encodeURIComponent(search)}`;
    if (status) url += `&status=${status}`;

    try {
        currentSuppliers = await ApiClient.get(url);
        renderSuppliersTable(currentSuppliers);
    } catch (err) {
        console.error('Failed to load suppliers:', err);
    }
}

function renderSuppliersTable(suppliers) {
    const tbody = document.getElementById('suppliers-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (suppliers.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    <i class="fas fa-truck empty-icon"></i>
                    <p>No suppliers found.</p>
                </td>
            </tr>
        `;
        return;
    }

    const currentUser = ApiClient.getUser();
    const canManage = currentUser && ['admin', 'manager'].includes(currentUser.role);

    suppliers.forEach(s => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${s.name}</strong></td>
            <td>${s.contact_person}</td>
            <td>${s.email}<br><small style="color:var(--text-dim);">${s.phone}</small></td>
            <td><small>${s.address}</small></td>
            <td><span class="badge badge-info">${s.product_count} Products</span></td>
            <td><span class="badge ${s.status === 'ACTIVE' ? 'badge-success' : 'badge-danger'}">${s.status}</span></td>
            <td>
                ${canManage ? `
                    <button class="btn btn-secondary btn-sm" onclick="openEditSupplierModal(${s.id})"><i class="fas fa-edit"></i> Edit</button>
                    ${s.status === 'ACTIVE' ? `<button class="btn btn-danger btn-sm" onclick="deactivateSupplier(${s.id})"><i class="fas fa-ban"></i></button>` : ''}
                ` : '<span style="color:var(--text-dim);">Read Only</span>'}
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function openAddSupplierModal() {
    document.getElementById('modal-supplier-title').textContent = 'Add Supplier';
    document.getElementById('supplier-id').value = '';
    document.getElementById('supplier-name').value = '';
    document.getElementById('supplier-contact').value = '';
    document.getElementById('supplier-email').value = '';
    document.getElementById('supplier-phone').value = '';
    document.getElementById('supplier-address').value = '';

    document.getElementById('supplier-modal').classList.add('active');
}

function openEditSupplierModal(supplierId) {
    const s = currentSuppliers.find(item => item.id === supplierId);
    if (!s) return;

    document.getElementById('modal-supplier-title').textContent = 'Edit Supplier';
    document.getElementById('supplier-id').value = s.id;
    document.getElementById('supplier-name').value = s.name;
    document.getElementById('supplier-contact').value = s.contact_person;
    document.getElementById('supplier-email').value = s.email;
    document.getElementById('supplier-phone').value = s.phone;
    document.getElementById('supplier-address').value = s.address;

    document.getElementById('supplier-modal').classList.add('active');
}

function closeSupplierModal() {
    document.getElementById('supplier-modal').classList.remove('active');
}

async function handleSupplierSubmit(e) {
    e.preventDefault();

    const id = document.getElementById('supplier-id').value;
    const name = document.getElementById('supplier-name').value.trim();
    const contact_person = document.getElementById('supplier-contact').value.trim();
    const email = document.getElementById('supplier-email').value.trim();
    const phone = document.getElementById('supplier-phone').value.trim();
    const address = document.getElementById('supplier-address').value.trim();

    const payload = { name, contact_person, email, phone, address, status: 'ACTIVE' };

    try {
        if (id) {
            await ApiClient.put(`/suppliers/${id}`, payload);
            ApiClient.showToast('Supplier updated successfully!', 'success');
        } else {
            await ApiClient.post('/suppliers', payload);
            ApiClient.showToast('Supplier added successfully!', 'success');
        }
        closeSupplierModal();
        loadSuppliers();
    } catch (err) {
        console.error('Supplier submit error:', err);
    }
}

async function deactivateSupplier(supplierId) {
    if (!confirm('Are you sure you want to deactivate this supplier?')) return;
    try {
        await ApiClient.delete(`/suppliers/${supplierId}`);
        ApiClient.showToast('Supplier deactivated', 'info');
        loadSuppliers();
    } catch (err) {
        console.error('Deactivate supplier error:', err);
    }
}
