// Authentication & Page Access Control Guard

document.addEventListener('DOMContentLoaded', async () => {
    // Restore sidebar collapse state
    if (localStorage.getItem('sidebar_collapsed') === 'true') {
        document.body.classList.add('sidebar-collapsed');
    }

    const isLoginPage = window.location.pathname.endsWith('login.html');
    const token = ApiClient.getToken();

    if (!token && !isLoginPage) {
        window.location.href = 'login.html';
        return;
    }

    if (token && isLoginPage) {
        window.location.href = 'dashboard.html';
        return;
    }

    if (token && !isLoginPage) {
        try {
            const user = await ApiClient.get('/auth/me');
            ApiClient.setUser(user);
            updateUserUI(user);
            fetchAlertCount();
        } catch (err) {
            console.error('Failed to fetch user state:', err);
        }
    }

    setupNavigation();
});

function updateUserUI(user) {
    if (!user) return;

    const nameElements = document.querySelectorAll('.user-name');
    nameElements.forEach(el => el.textContent = user.name);

    const avatarElements = document.querySelectorAll('.user-avatar');
    avatarElements.forEach(el => el.textContent = user.name.charAt(0).toUpperCase());

    const badgeElements = document.querySelectorAll('.user-role-badge');
    badgeElements.forEach(el => {
        el.textContent = user.role;
        el.className = `user-role-badge role-${user.role}`;
    });

    // Enforce role visibility in UI
    document.querySelectorAll('[data-role]').forEach(el => {
        const allowed = el.getAttribute('data-role').split(',');
        if (!allowed.includes(user.role)) {
            el.style.display = 'none';
        }
    });
}

function setupNavigation() {
    const logoutBtn = document.getElementById('btn-logout');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            ApiClient.removeToken();
            ApiClient.showToast('Logged out successfully', 'info');
            setTimeout(() => {
                window.location.href = 'login.html';
            }, 600);
        });
    }

    // Sidebar Collapse Toggle Button
    const sidebarToggleBtn = document.getElementById('sidebar-toggle-btn');
    if (sidebarToggleBtn) {
        sidebarToggleBtn.addEventListener('click', () => {
            document.body.classList.toggle('sidebar-collapsed');
            const isCollapsed = document.body.classList.contains('sidebar-collapsed');
            localStorage.setItem('sidebar_collapsed', isCollapsed);
        });
    }

    // Mobile nav drawer
    const toggleBtn = document.getElementById('mobile-nav-toggle');
    const sidebar = document.querySelector('.sidebar');
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('active');
        });
    }

    // Highlight current menu link
    const currentPath = window.location.pathname.split('/').pop() || 'dashboard.html';
    document.querySelectorAll('.nav-item').forEach(link => {
        const href = link.getAttribute('href');
        if (href === currentPath) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

async function fetchAlertCount() {
    try {
        const alerts = await ApiClient.get('/alerts?status=ACTIVE');
        const badge = document.getElementById('alert-badge-count');
        if (badge) {
            if (alerts.length > 0) {
                badge.textContent = alerts.length;
                badge.style.display = 'inline-block';
            } else {
                badge.style.display = 'none';
            }
        }
    } catch (err) {
        console.error('Error fetching alert count:', err);
    }
}
