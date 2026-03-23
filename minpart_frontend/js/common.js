// Общие функции для всех страниц

// Функции для модального окна входа администратора
function openAdminLogin() {
    document.getElementById('admin-modal').style.display = 'block';
    setupAdminLoginForm();
}

function closeAdminLogin() {
    document.getElementById('admin-modal').style.display = 'none';
}

function setupAdminLoginForm() {
    const form = document.getElementById('admin-login-form');
    const messageDiv = document.getElementById('login-message');
    
    if (!form) return;
    
    form.onsubmit = async (e) => {
        e.preventDefault();
        const username = document.getElementById('admin-username').value;
        const password = document.getElementById('admin-password').value;
        
        messageDiv.className = 'form-message';
        messageDiv.style.display = 'none';
        const response = await adminAPI.login(username, password);
        saveAuthToken(response.access_token);
        window.location.href = 'admin.html';
    };
}

// Закрытие модального окна при клике вне его
window.onclick = function(event) {
    const adminModal = document.getElementById('admin-modal');
    if (event.target == adminModal) {
        closeAdminLogin();
    }
}
