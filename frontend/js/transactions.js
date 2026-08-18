// Transaction History & Audit Trail Module

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.endsWith('transactions.html')) {
        initTransactionsPage();
    }
});

async function initTransactionsPage() {
    loadTransactions();

    document.getElementById('filter-tx-type')?.addEventListener('change', () => loadTransactions());
    document.getElementById('filter-tx-start')?.addEventListener('change', () => loadTransactions());
    document.getElementById('filter-tx-end')?.addEventListener('change', () => loadTransactions());
}

async function loadTransactions() {
    const type = document.getElementById('filter-tx-type')?.value || '';
    const startDate = document.getElementById('filter-tx-start')?.value || '';
    const endDate = document.getElementById('filter-tx-end')?.value || '';

    let url = '/transactions?limit=100';
    if (type) url += `&transaction_type=${type}`;
    if (startDate) url += `&start_date=${startDate}`;
    if (endDate) url += `&end_date=${endDate}`;

    try {
        const txs = await ApiClient.get(url);
        renderTransactionsTable(txs);
    } catch (err) {
        console.error('Failed to load transactions:', err);
    }
}

function renderTransactionsTable(transactions) {
    const tbody = document.getElementById('transactions-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (transactions.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="8" class="empty-state">
                    <i class="fas fa-history empty-icon"></i>
                    <p>No inventory transaction records found.</p>
                </td>
            </tr>
        `;
        return;
    }

    transactions.forEach(tx => {
        let badgeClass = 'badge-info';
        if (tx.transaction_type === 'STOCK_IN') badgeClass = 'badge-success';
        if (tx.transaction_type === 'STOCK_OUT') badgeClass = 'badge-danger';
        if (tx.transaction_type === 'ADJUSTMENT') badgeClass = 'badge-warning';
        if (tx.transaction_type === 'TRANSFER') badgeClass = 'badge-info';

        const txDate = new Date(tx.transaction_date).toLocaleString();

        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><code>#TX-${tx.id}</code></td>
            <td><strong>${tx.product_name}</strong><br><small style="color:var(--text-dim);">${tx.product_sku}</small></td>
            <td>${tx.warehouse_name}</td>
            <td><span class="badge ${badgeClass}">${tx.transaction_type.replace('_', ' ')}</span></td>
            <td><strong>${tx.quantity > 0 ? '+' + tx.quantity : tx.quantity}</strong></td>
            <td><code>${tx.reference_number}</code></td>
            <td>${tx.user_name || 'System'}</td>
            <td><small style="color:var(--text-dim);">${txDate}</small></td>
        `;
        tbody.appendChild(tr);
    });
}
