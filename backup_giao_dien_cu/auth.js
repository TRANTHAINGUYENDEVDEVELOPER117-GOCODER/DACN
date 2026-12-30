// Định nghĩa các vai trò và quyền
const ROLES = {
    ADMIN: 'admin',
    ANALYST: 'analyst',
    VIEWER: 'viewer'
};

const PERMISSIONS = {
    [ROLES.ADMIN]: [
        'view_logs',
        'analyze_files',
        'manage_users',
        'view_dashboard',
        'delete_files',
        'export_reports',
        'manage_system'
    ],
    [ROLES.ANALYST]: [
        'view_logs',
        'analyze_files',
        'view_dashboard',
        'export_reports'
    ],
    [ROLES.VIEWER]: [
        'view_logs',
        'view_dashboard'
    ]
};

// Bản cũ lưu tài khoản kèm mật khẩu trong trình duyệt, xóa đi
localStorage.removeItem('users');

function escapeHtml(value) {
    const div = document.createElement('div');
    div.textContent = value ?? '';
    return div.innerHTML.replace(/"/g, '&quot;');
}

// Lấy danh sách người dùng từ server (chỉ admin)
async function getUsers() {
    const response = await fetch('/api/users');
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Không tải được danh sách người dùng');
    return data.users;
}

// Lưu thông tin người dùng đã đăng nhập
let currentUser = null;

// Xử lý đăng nhập
async function handleLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();
        
        if (data.success) {
            // Lưu thông tin đăng nhập
            currentUser = {
                id: data.user.id,
                username: data.user.username,
                fullName: data.user.full_name,
                role: data.user.role,
                permissions: PERMISSIONS[data.user.role]
            };
            
            // Chuyển hướng đến trang chủ
            window.location.href = '/';
        } else {
            alert(data.message || 'Tên đăng nhập hoặc mật khẩu không đúng!');
        }
    } catch (error) {
        console.error('Lỗi đăng nhập:', error);
        alert('Có lỗi xảy ra khi đăng nhập!');
    }
}

// Xử lý đăng ký
async function handleRegister(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    const fullName = document.getElementById('fullName').value;
    
    if (password !== confirmPassword) {
        alert('Mật khẩu xác nhận không khớp!');
        return;
    }
    
    // Validate email format
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        alert('Email không hợp lệ!');
        return;
    }
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username,
                email,
                password,
                full_name: fullName
            })
        });

        const data = await response.json();
        
        if (response.ok) {
            alert(`Đăng ký thành công!\n\n✅ ${data.info || ''}\n\nVui lòng đăng nhập.`);
            window.location.href = '/login';
        } else {
            alert(data.error || 'Có lỗi xảy ra khi đăng ký!');
        }
    } catch (error) {
        console.error('Lỗi đăng ký:', error);
        alert('Có lỗi xảy ra khi đăng ký!');
    }
}

// Kiểm tra trạng thái đăng nhập
async function checkAuth() {
    try {
        const response = await fetch('/api/check-auth');
        const data = await response.json();
        
        if (!data.authenticated) {
            // Chỉ redirect nếu KHÔNG phải trang login/register
            if (!window.location.pathname.includes('login') && 
                !window.location.pathname.includes('register')) {
                window.location.href = '/login';
            }
            return;
        }
        
        // Fix: API trả về flat structure, không có nested .user
        currentUser = {
            id: data.user_id || (data.user && data.user.id),
            username: data.username || (data.user && data.user.username),
            fullName: data.full_name || (data.user && data.user.full_name) || data.username,
            role: data.role || (data.user && data.user.role),
            permissions: PERMISSIONS[data.role || (data.user && data.user.role)]
        };
        
        updateUI();
    } catch (error) {
        console.error('Lỗi kiểm tra đăng nhập:', error);
        // Không redirect nếu đang ở trang login/register
        if (!window.location.pathname.includes('login') && 
            !window.location.pathname.includes('register')) {
            window.location.href = '/login';
        }
    }
}

// Cập nhật thông tin user từ session (không check auth API)
async function updateUserInfoFromSession() {
    try {
        // Fetch user info một lần duy nhất
        const response = await fetch('/api/check-auth', {
            credentials: 'include'
        });
        const data = await response.json();
        
        if (data.authenticated) {
            // Set currentUser để permissions work
            currentUser = {
                id: data.user_id,
                username: data.username,
                email: data.email,
                fullName: data.username, // Fallback
                role: data.role,
                permissions: PERMISSIONS[data.role] || PERMISSIONS.viewer
            };
            
            // Ẩn nút Login/Register
            const loginBtn = document.getElementById('loginBtn');
            const registerBtn = document.getElementById('registerBtn');
            if (loginBtn) loginBtn.classList.add('d-none');
            if (registerBtn) registerBtn.classList.add('d-none');
            
            // Hiện User Dropdown
            const userDropdownContainer = document.getElementById('userDropdownContainer');
            if (userDropdownContainer) {
                userDropdownContainer.classList.remove('d-none');
            }
            
            // Cập nhật thông tin hiển thị
            const displayUsername = document.getElementById('displayUsername');
            const displayEmail = document.getElementById('displayEmail');
            const displayRole = document.getElementById('displayRole');
            
            if (displayUsername) displayUsername.textContent = data.username || 'User';
            if (displayEmail) displayEmail.textContent = data.email || 'No email';
            if (displayRole) {
                displayRole.textContent = getRoleDisplayName(data.role);
                displayRole.className = `badge ms-1 ${getRoleBadgeClass(data.role)}`;
            }
            
            // Hiện menu Admin nếu là admin
            const adminMenuContainer = document.getElementById('adminMenuContainer');
            const adminDivider = document.getElementById('adminDivider');
            if (data.role === 'admin') {
                if (adminMenuContainer) adminMenuContainer.classList.remove('d-none');
                if (adminDivider) adminDivider.classList.remove('d-none');
            } else {
                if (adminMenuContainer) adminMenuContainer.classList.add('d-none');
                if (adminDivider) adminDivider.classList.add('d-none');
            }
            
        } else {
            // Chưa đăng nhập - Hiện nút Login/Register
            showGuestUI();
        }
    } catch (error) {
        console.error('Error fetching user info:', error);
        showGuestUI();
    }
}

// Hiển thị UI cho khách (chưa đăng nhập)
function showGuestUI() {
    const loginBtn = document.getElementById('loginBtn');
    const registerBtn = document.getElementById('registerBtn');
    const userDropdownContainer = document.getElementById('userDropdownContainer');
    
    if (loginBtn) loginBtn.classList.remove('d-none');
    if (registerBtn) registerBtn.classList.remove('d-none');
    if (userDropdownContainer) userDropdownContainer.classList.add('d-none');
}

// Lấy tên hiển thị cho vai trò
function getRoleDisplayName(role) {
    const roleNames = {
        'admin': 'Admin',
        'analyst': 'Analyst',
        'viewer': 'Viewer'
    };
    return roleNames[role] || role || 'User';
}

// Lấy class badge cho vai trò
function getRoleBadgeClass(role) {
    const badgeClasses = {
        'admin': 'bg-danger',
        'analyst': 'bg-primary',
        'viewer': 'bg-secondary'
    };
    return badgeClasses[role] || 'bg-secondary';
}

// Cập nhật giao diện dựa trên quyền
function updateUI() {
    const userInfo = document.getElementById('userInfo');
    if (userInfo) {
        userInfo.innerHTML = `
            <li class="nav-item dropdown">
                <a class="nav-link dropdown-toggle" href="#" id="userDropdown" role="button" data-bs-toggle="dropdown">
                    <i class="fas fa-user-circle me-1"></i>${currentUser.fullName}
                </a>
                <ul class="dropdown-menu dropdown-menu-end">
                    ${currentUser.role === ROLES.ADMIN ? `
                    <li><a class="dropdown-item" href="#" onclick="showUserManagement()">
                        <i class="fas fa-users-cog me-2"></i>Quản lý người dùng
                    </a></li>
                    <li><hr class="dropdown-divider"></li>
                    ` : ''}
                    <li><a class="dropdown-item" href="#" onclick="logout()">
                        <i class="fas fa-sign-out-alt me-2"></i>Đăng xuất
                    </a></li>
                </ul>
            </li>
        `;
    }
    
    // Ẩn/hiện các phần tử dựa trên quyền
    const elements = document.querySelectorAll('[data-require-permission]');
    elements.forEach(element => {
        const requiredPermission = element.getAttribute('data-require-permission');
        if (!currentUser.permissions.includes(requiredPermission)) {
            element.style.display = 'none';
        }
    });

    // Ẩn phần upload và phân tích nếu không có quyền analyze_files
    const uploadSection = document.getElementById('upload-section');
    const analysisSection = document.getElementById('analysis-section');
    if (!currentUser.permissions.includes('analyze_files')) {
        if (uploadSection) uploadSection.style.display = 'none';
        if (analysisSection) analysisSection.style.display = 'none';
    }
}

// Kiểm tra quyền trước khi phân tích
function checkAnalysisPermission() {
    // FIX: Luôn cho phép phân tích nếu đã login
    // Server sẽ check permissions ở backend
    return true;
    
    /* Old permission check - disabled
    if (!currentUser || !currentUser.permissions.includes('analyze_files')) {
        alert('Bạn không có quyền phân tích file!');
        return false;
    }
    return true;
    */
}

// Xử lý đăng xuất
async function logout() {
    try {
        const response = await fetch('/api/logout', {
            method: 'POST'
        });
        
        if (response.ok) {
            window.location.href = '/login';
        } else {
            alert('Có lỗi xảy ra khi đăng xuất!');
        }
    } catch (error) {
        console.error('Lỗi đăng xuất:', error);
        alert('Có lỗi xảy ra khi đăng xuất!');
    }
}

// Xóa người dùng
async function deleteUser(userId) {
    try {
        const response = await fetch(`/delete_user/${userId}`, { method: 'DELETE' });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error);
        alert('Xóa người dùng thành công!');
        return true;
    } catch (error) {
        console.error('Lỗi khi xóa người dùng:', error);
        alert(`Không xóa được người dùng: ${error.message}`);
        return false;
    }
}

// Đổi vai trò người dùng
async function changeUserRole(select, userId) {
    try {
        const response = await fetch(`/api/users/${userId}/role`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ role: select.value })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error);
        select.dataset.current = select.value;
        alert('Đã cập nhật vai trò!');
    } catch (error) {
        select.value = select.dataset.current;
        alert(`Không đổi được vai trò: ${error.message}`);
    }
}

// Hiển thị quản lý người dùng
async function showUserManagement() {
    let users;
    try {
        users = await getUsers();
    } catch (error) {
        alert(error.message);
        return;
    }
    const roleOptions = current => Object.values(ROLES).map(role =>
        `<option value="${role}" ${role === current ? 'selected' : ''}>${getRoleDisplayName(role)}</option>`
    ).join('');
    const userList = users.map(user => `
        <tr>
            <td>${user.id}</td>
            <td>${escapeHtml(user.username)}</td>
            <td>${escapeHtml(user.full_name)}</td>
            <td>
                <select class="form-select form-select-sm" data-current="${escapeHtml(user.role)}"
                        onchange="changeUserRole(this, ${user.id})">${roleOptions(user.role)}</select>
            </td>
            <td>
                <button class="btn btn-danger btn-sm" onclick="confirmDeleteUser(${user.id})">
                    <i class="fas fa-trash"></i> Xóa
                </button>
            </td>
        </tr>
    `).join('');

    const modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.id = 'userManagementModal';
    modal.innerHTML = `
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">Quản lý người dùng</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <table class="table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Username</th>
                                <th>Họ tên</th>
                                <th>Vai trò</th>
                                <th>Thao tác</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${userList}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
    const modalInstance = new bootstrap.Modal(modal);
    modalInstance.show();
    
    modal.addEventListener('hidden.bs.modal', () => {
        document.body.removeChild(modal);
    });
}

// Xác nhận xóa người dùng
async function confirmDeleteUser(userId) {
    if (confirm('Bạn có chắc chắn muốn xóa người dùng này?')) {
        const success = await deleteUser(userId);
        if (success) {
            // Đóng modal và cập nhật lại danh sách
            const modal = document.getElementById('userManagementModal');
            if (modal) {
                const modalInstance = bootstrap.Modal.getInstance(modal);
                modalInstance.hide();
                showUserManagement();
            }
        }
    }
}

// Thêm event listeners
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
    
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }
    
    // FIX INFINITE LOOP: Không tự động check auth
    // Server-side đã handle redirect, không cần client-side check
    // Chỉ check khi cần (khi user thực hiện action)
    
    // Nếu ở trang chính và có element user info, update nó
    const currentPath = window.location.pathname;
    const isMainPage = currentPath === '/' || currentPath === '/index.html';
    
    if (isMainPage) {
        // Chỉ update UI, không redirect
        updateUserInfoFromSession();
    }

    // FIX: Không cần check permission ở client-side
    // Server sẽ check ở backend khi user submit file
    // Xóa listener cũ để tránh blocking
    /*
    const analyzeBtn = document.getElementById('analyze-btn');
    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', (e) => {
            if (!checkAnalysisPermission()) {
                e.preventDefault();
                return false;
            }
        });
    }
    */
}); 