// Core Inventory Operations JavaScript (Stock In, Stock Out, Adjustment, Transfer)

let inventoryList = [];
let allProducts = [];
let allWarehouses = [];

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.endsWith('inventory.html')) {
        initInventoryPage();
    }
});

async function initInventoryPage() {
    await Promise.all([loadProductsList(), loadWarehousesList()]);
    loadInventory();

    document.getElementById('search-inventory')?.addEventListener('input', () => loadInventory());
    document.getElementById('filter-inv-warehouse')?.addEventListener('change', () => loadInventory());

    // Form handlers
    document.getElementById('stock-in-form')?.addEventListener('submit', handleStockInSubmit);
    document.getElementById('stock-out-form')?.addEventListener('submit', handleStockOutSubmit);
    document.getElementById('stock-adj-form')?.addEventListener('submit', handleStockAdjSubmit);
    document.getElementById('stock-transfer-form')?.addEventListener('submit', handleStockTransferSubmit);
}

async function loadProductsList() {
    allProducts = await ApiClient.get('/products?status=ACTIVE&limit=100');
    populateProductSelects();
}

async function loadWarehousesList() {
    allWarehouses = await ApiClient.get('/warehouses?status=ACTIVE');
    populateWarehouseSelects();
}

function populateProductSelects() {
    const selects = [
        'stockin-product', 'stockout-product', 'adj-product', 'transfer-product'
    ];
    selects.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            let html = '<option value="" disabled selected>Select Product</option>';
            allProducts.forEach(p => {
                html += `<option value="${p.id}">${p.name} (${p.sku})</option>`;
            });
            el.innerHTML = html;
        }
    });
}

function populateWarehouseSelects() {
    const filterEl = document.getElementById('filter-inv-warehouse');
    if (filterEl) {
        let html = '<option value="">All Warehouses</option>';
        allWarehouses.forEach(w => html += `<option value="${w.id}">${w.name}</option>`);
        filterEl.innerHTML = html;
    }

    const modalSelects = ['stockin-warehouse', 'stockout-warehouse', 'adj-warehouse', 'transfer-from-wh', 'transfer-to-wh'];
    modalSelects.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            let html = '<option value="" disabled selected>Select Warehouse</option>';
            allWarehouses.forEach(w => html += `<option value="${w.id}">${w.name}</option>`);
            el.innerHTML = html;
        }
    });
}

async function loadInventory() {
    const search = document.getElementById('search-inventory')?.value.trim() || '';
    const warehouseId = document.getElementById('filter-inv-warehouse')?.value || '';

    let url = '/inventory?';
    if (search) url += `&search=${encodeURIComponent(search)}`;
    if (warehouseId) url += `&warehouse_id=${warehouseId}`;

    try {
        inventoryList = await ApiClient.get(url);
        renderInventoryTable(inventoryList);
    } catch (err) {
        console.error('Failed to load inventory:', err);
    }
}

function renderInventoryTable(items) {
    const tbody = document.getElementById('inventory-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (items.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    <i class="fas fa-boxes empty-icon"></i>
                    <p>No inventory stock records found.</p>
                </td>
            </tr>
        `;
        return;
    }

    items.forEach(inv => {
        const updated = new Date(inv.last_updated).toLocaleString();
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><code>${inv.product_sku || '-'}</code></td>
            <td><strong>${inv.product_name || '-'}</strong></td>
            <td>${inv.warehouse_name || '-'}</td>
            <td><strong>${inv.quantity}</strong></td>
            <td>${inv.reserved_quantity}</td>
            <td><strong style="color: var(--success);">${inv.available_quantity}</strong></td>
            <td><small style="color:var(--text-dim);">${updated}</small></td>
        `;
        tbody.appendChild(tr);
    });
}

/* Modals openers */
function openStockInModal() {
    document.getElementById('stock-in-modal').classList.add('active');
}
function closeStockInModal() {
    document.getElementById('stock-in-modal').classList.remove('active');
}

function openStockOutModal() {
    document.getElementById('stock-out-modal').classList.add('active');
}
function closeStockOutModal() {
    document.getElementById('stock-out-modal').classList.remove('active');
}

function openStockAdjModal() {
    document.getElementById('stock-adj-modal').classList.add('active');
}
function closeStockAdjModal() {
    document.getElementById('stock-adj-modal').classList.remove('active');
}

function openStockTransferModal() {
    document.getElementById('stock-transfer-modal').classList.add('active');
}
function closeStockTransferModal() {
    document.getElementById('stock-transfer-modal').classList.remove('active');
}

/* Form Handlers */
async function handleStockInSubmit(e) {
    e.preventDefault();
    const product_id = parseInt(document.getElementById('stockin-product').value);
    const warehouse_id = parseInt(document.getElementById('stockin-warehouse').value);
    const quantity = parseInt(document.getElementById('stockin-qty').value);
    const reference_number = document.getElementById('stockin-ref').value.trim();
    const notes = document.getElementById('stockin-notes').value.trim();

    try {
        await ApiClient.post('/inventory/stock-in', { product_id, warehouse_id, quantity, reference_number, notes });
        ApiClient.showToast('Stock In recorded successfully!', 'success');
        closeStockInModal();
        loadInventory();
    } catch (err) {
        console.error('Stock In error:', err);
    }
}

async function handleStockOutSubmit(e) {
    e.preventDefault();
    const product_id = parseInt(document.getElementById('stockout-product').value);
    const warehouse_id = parseInt(document.getElementById('stockout-warehouse').value);
    const quantity = parseInt(document.getElementById('stockout-qty').value);
    const reference_number = document.getElementById('stockout-ref').value.trim();
    const notes = document.getElementById('stockout-notes').value.trim();

    try {
        await ApiClient.post('/inventory/stock-out', { product_id, warehouse_id, quantity, reference_number, notes });
        ApiClient.showToast('Stock Out completed successfully!', 'success');
        closeStockOutModal();
        loadInventory();
    } catch (err) {
        console.error('Stock Out error:', err);
    }
}

async function handleStockAdjSubmit(e) {
    e.preventDefault();
    const product_id = parseInt(document.getElementById('adj-product').value);
    const warehouse_id = parseInt(document.getElementById('adj-warehouse').value);
    const new_quantity = parseInt(document.getElementById('adj-qty').value);
    const reference_number = document.getElementById('adj-ref').value.trim();
    const notes = document.getElementById('adj-reason').value.trim();

    try {
        await ApiClient.post('/inventory/adjust', { product_id, warehouse_id, new_quantity, reference_number, notes });
        ApiClient.showToast('Stock adjusted successfully!', 'success');
        closeStockAdjModal();
        loadInventory();
    } catch (err) {
        console.error('Stock adjustment error:', err);
    }
}

async function handleStockTransferSubmit(e) {
    e.preventDefault();
    const product_id = parseInt(document.getElementById('transfer-product').value);
    const from_warehouse_id = parseInt(document.getElementById('transfer-from-wh').value);
    const to_warehouse_id = parseInt(document.getElementById('transfer-to-wh').value);
    const quantity = parseInt(document.getElementById('transfer-qty').value);
    const reference_number = document.getElementById('transfer-ref').value.trim();
    const notes = document.getElementById('transfer-notes').value.trim();

    try {
        const res = await ApiClient.post('/inventory/transfer', { product_id, from_warehouse_id, to_warehouse_id, quantity, reference_number, notes });
        ApiClient.showToast(res.message || 'Stock transfer completed!', 'success');
        closeStockTransferModal();
        loadInventory();
    } catch (err) {
        console.error('Stock transfer error:', err);
    }
}
