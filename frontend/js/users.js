// User Management Module (Admin Only)

let currentUsersList = [];

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.endsWith('users.html')) {
        initUsersPage();
    }
});

function initUsersPage() {
    loadUsers();
    document.getElementById('search-users')?.addEventListener('input', () => loadUsers());
    document.getElementById('user-form')?.addEventListener('submit', handleUserSubmit);
}

async function loadUsers() {
    const search = document.getElementById('search-users')?.value.trim() || '';
    let url = '/users?limit=100';
    if (search) url += `&search=${encodeURIComponent(search)}`;

    try {
        currentUsersList = await ApiClient.get(url);
        renderUsersTable(currentUsersList);
    } catch (err) {
        console.error('Failed to load users:', err);
    }
}

function renderUsersTable(users) {
    const tbody = document.getElementById('users-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (users.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="empty-state">
                    <i class="fas fa-users-cog empty-icon"></i>
                    <p>No user accounts found.</p>
                </td>
            </tr>
        `;
        return;
    }

    users.forEach(u => {
        const createdDate = new Date(u.created_at).toLocaleDateString();
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${u.name}</strong></td>
            <td>${u.email}</td>
            <td><span class="user-role-badge role-${u.role}">${u.role}</span></td>
            <td><span class="badge ${u.is_active ? 'badge-success' : 'badge-danger'}">${u.is_active ? 'Active' : 'Inactive'}</span></td>
            <td><small style="color:var(--text-dim);">${createdDate}</small></td>
            <td>
                <button class="btn btn-secondary btn-sm" onclick="openEditUserModal(${u.id})"><i class="fas fa-edit"></i> Edit</button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function openAddUserModal() {
    document.getElementById('modal-user-title').textContent = 'Add New User';
    document.getElementById('user-id').value = '';
    document.getElementById('user-name').value = '';
    document.getElementById('user-email').value = '';
    document.getElementById('user-password').value = '';
    document.getElementById('user-password').required = true;
    document.getElementById('user-role').value = 'staff';
    document.getElementById('user-active').checked = true;

    document.getElementById('user-modal').classList.add('active');
}

function openEditUserModal(userId) {
    const u = currentUsersList.find(item => item.id === userId);
    if (!u) return;

    document.getElementById('modal-user-title').textContent = 'Edit User';
    document.getElementById('user-id').value = u.id;
    document.getElementById('user-name').value = u.name;
    document.getElementById('user-email').value = u.email;
    document.getElementById('user-password').value = '';
    document.getElementById('user-password').required = false;
    document.getElementById('user-role').value = u.role;
    document.getElementById('user-active').checked = u.is_active;

    document.getElementById('user-modal').classList.add('active');
}

function closeUserModal() {
    document.getElementById('user-modal').classList.remove('active');
}

async function handleUserSubmit(e) {
    e.preventDefault();

    const id = document.getElementById('user-id').value;
    const name = document.getElementById('user-name').value.trim();
    const email = document.getElementById('user-email').value.trim();
    const password = document.getElementById('user-password').value;
    const role = document.getElementById('user-role').value;
    const is_active = document.getElementById('user-active').checked;

    const payload = { name, email, role, is_active };
    if (password) payload.password = password;

    try {
        if (id) {
            await ApiClient.put(`/users/${id}`, payload);
            ApiClient.showToast('User account updated successfully!', 'success');
        } else {
            await ApiClient.post('/users', payload);
            ApiClient.showToast('User account created successfully!', 'success');
        }
        closeUserModal();
        loadUsers();
    } catch (err) {
        console.error('User submit error:', err);
    }
}
