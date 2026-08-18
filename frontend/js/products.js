// Products Module JavaScript

let currentProducts = [];
let categoriesList = [];
let suppliersList = [];
let searchDebounceTimeout = null;

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.endsWith('products.html')) {
        initProductsPage();
    }
});

async function initProductsPage() {
    await Promise.all([loadCategoriesDropdown(), loadSuppliersDropdown()]);
    loadProducts();

    // Attach search input listener with debouncing
    const searchInput = document.getElementById('search-products');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            clearTimeout(searchDebounceTimeout);
            searchDebounceTimeout = setTimeout(() => {
                loadProducts();
            }, 300);
        });
    }

    // Attach filter dropdown listeners
    document.getElementById('filter-category')?.addEventListener('change', loadProducts);
    document.getElementById('filter-supplier')?.addEventListener('change', loadProducts);
    document.getElementById('filter-status')?.addEventListener('change', loadProducts);
    document.getElementById('filter-stock-status')?.addEventListener('change', loadProducts);

    // Form submit listener
    document.getElementById('product-form')?.addEventListener('submit', handleProductFormSubmit);
}

async function loadCategoriesDropdown() {
    categoriesList = await ApiClient.get('/categories');
    const selectFilter = document.getElementById('filter-category');
    const formSelect = document.getElementById('product-category');

    let optionsHtml = '<option value="">All Categories</option>';
    let formOptionsHtml = '<option value="" disabled selected>Select Category</option>';

    categoriesList.forEach(c => {
        optionsHtml += `<option value="${c.id}">${c.name}</option>`;
        formOptionsHtml += `<option value="${c.id}">${c.name}</option>`;
    });

    if (selectFilter) selectFilter.innerHTML = optionsHtml;
    if (formSelect) formSelect.innerHTML = formOptionsHtml;
}

async function loadSuppliersDropdown() {
    suppliersList = await ApiClient.get('/suppliers?status=ACTIVE');
    const selectFilter = document.getElementById('filter-supplier');
    const formSelect = document.getElementById('product-supplier');

    let optionsHtml = '<option value="">All Suppliers</option>';
    let formOptionsHtml = '<option value="" disabled selected>Select Supplier</option>';

    suppliersList.forEach(s => {
        optionsHtml += `<option value="${s.id}">${s.name}</option>`;
        formOptionsHtml += `<option value="${s.id}">${s.name}</option>`;
    });

    if (selectFilter) selectFilter.innerHTML = optionsHtml;
    if (formSelect) formSelect.innerHTML = formOptionsHtml;
}

async function loadProducts() {
    const search = document.getElementById('search-products')?.value.trim() || '';
    const categoryId = document.getElementById('filter-category')?.value || '';
    const supplierId = document.getElementById('filter-supplier')?.value || '';
    const status = document.getElementById('filter-status')?.value || '';
    const stockStatus = document.getElementById('filter-stock-status')?.value || '';

    let url = '/products?limit=100';
    if (search) url += `&search=${encodeURIComponent(search)}`;
    if (categoryId) url += `&category_id=${categoryId}`;
    if (supplierId) url += `&supplier_id=${supplierId}`;
    if (status) url += `&status=${status}`;
    if (stockStatus) url += `&stock_status=${stockStatus}`;

    try {
        currentProducts = await ApiClient.get(url);
        renderProductsTable(currentProducts);
    } catch (err) {
        console.error('Failed to load products:', err);
    }
}

function renderProductsTable(products) {
    const tbody = document.getElementById('products-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (products.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="9" class="empty-state">
                    <i class="fas fa-box-open empty-icon"></i>
                    <p>No products found matching your filters.</p>
                </td>
            </tr>
        `;
        return;
    }

    const currentUser = ApiClient.getUser();
    const canManage = currentUser && ['admin', 'manager'].includes(currentUser.role);

    products.forEach(p => {
        let badgeClass = 'badge-success';
        if (p.stock_status === 'LOW_STOCK') badgeClass = 'badge-warning';
        if (p.stock_status === 'OUT_OF_STOCK') badgeClass = 'badge-danger';
        if (p.status === 'INACTIVE') badgeClass = 'badge-secondary';

        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><code>${p.sku}</code></td>
            <td class="cell-wrap"><strong>${p.name}</strong></td>
            <td>${p.category ? p.category.name : '-'}</td>
            <td>${p.supplier ? p.supplier.name : '-'}</td>
            <td>$${parseFloat(p.unit_price).toFixed(2)}</td>
            <td><strong>${p.available_quantity}</strong> ${p.unit}</td>
            <td>${p.reorder_level} ${p.unit}</td>
            <td><span class="badge ${badgeClass}">${p.stock_status.replace('_', ' ')}</span></td>
            <td>
                ${canManage ? `
                    <div class="action-buttons-group">
                        <button class="btn btn-secondary btn-sm" onclick="openEditProductModal(${p.id})"><i class="fas fa-edit"></i> Edit</button>
                        ${p.status === 'ACTIVE' ? `<button class="btn btn-danger btn-sm" onclick="deactivateProduct(${p.id})" title="Deactivate Product"><i class="fas fa-ban"></i></button>` : ''}
                    </div>
                ` : '<span style="color:var(--text-dim);">Read Only</span>'}
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function openAddProductModal() {
    document.getElementById('modal-product-title').textContent = 'Add New Product';
    document.getElementById('product-id').value = '';
    document.getElementById('product-sku').value = '';
    document.getElementById('product-name').value = '';
    document.getElementById('product-description').value = '';
    document.getElementById('product-category').value = '';
    document.getElementById('product-supplier').value = '';
    document.getElementById('product-price').value = '';
    document.getElementById('product-reorder').value = '10';
    document.getElementById('product-unit').value = 'pcs';

    document.getElementById('product-modal').classList.add('active');
}

function openEditProductModal(productId) {
    const p = currentProducts.find(item => item.id === productId);
    if (!p) return;

    document.getElementById('modal-product-title').textContent = 'Edit Product';
    document.getElementById('product-id').value = p.id;
    document.getElementById('product-sku').value = p.sku;
    document.getElementById('product-name').value = p.name;
    document.getElementById('product-description').value = p.description || '';
    document.getElementById('product-category').value = p.category_id;
    document.getElementById('product-supplier').value = p.supplier_id;
    document.getElementById('product-price').value = p.unit_price;
    document.getElementById('product-reorder').value = p.reorder_level;
    document.getElementById('product-unit').value = p.unit;

    document.getElementById('product-modal').classList.add('active');
}

function closeProductModal() {
    document.getElementById('product-modal').classList.remove('active');
}

async function handleProductFormSubmit(e) {
    e.preventDefault();

    const id = document.getElementById('product-id').value;
    const sku = document.getElementById('product-sku').value.trim();
    const name = document.getElementById('product-name').value.trim();
    const description = document.getElementById('product-description').value.trim();
    const category_id = parseInt(document.getElementById('product-category').value);
    const supplier_id = parseInt(document.getElementById('product-supplier').value);
    const unit_price = parseFloat(document.getElementById('product-price').value);
    const reorder_level = parseInt(document.getElementById('product-reorder').value);
    const unit = document.getElementById('product-unit').value.trim();

    const payload = { sku, name, description, category_id, supplier_id, unit_price, reorder_level, unit };

    try {
        if (id) {
            await ApiClient.put(`/products/${id}`, payload);
            ApiClient.showToast('Product updated successfully!', 'success');
        } else {
            await ApiClient.post('/products', payload);
            ApiClient.showToast('Product added successfully!', 'success');
        }
        closeProductModal();
        loadProducts();
    } catch (err) {
        console.error('Save product error:', err);
    }
}

async function deactivateProduct(productId) {
    if (!confirm('Are you sure you want to deactivate this product?')) return;
    try {
        await ApiClient.delete(`/products/${productId}`);
        ApiClient.showToast('Product deactivated', 'info');
        loadProducts();
    } catch (err) {
        console.error('Deactivate product error:', err);
    }
}
