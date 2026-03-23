// Проверка авторизации
if (!getAuthToken()) {
    window.location.href = 'index.html';
}

let currentApplicationId = null;
let currentEquipmentId = null;
let currentServiceId = null;

document.addEventListener('DOMContentLoaded', async () => {
    await loadApplications();
});

// Загрузка заявок
async function loadApplications() {
    const applications = await adminAPI.getApplications();
    const listDiv = document.getElementById('applications-list');
    
    if (!applications || applications.length === 0) {
        listDiv.innerHTML = '<p>Заявок пока нет</p>';
        return;
    }
    
    listDiv.innerHTML = `
        <table class="admin-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Имя</th>
                    <th>Email</th>
                    <th>Статус</th>
                    <th>Дата</th>
                    <th>Действия</th>
                </tr>
            </thead>
            <tbody>
                ${applications.map(app => `
                    <tr>
                        <td>${app.id}</td>
                        <td>${app.customer_name || 'Не указано'}</td>
                        <td>${app.email || 'Не указано'}</td>
                        <td><span class="status-badge status-${(app.status || '').replace(/\s+/g, '-')}">${getStatusText(app.status)}</span></td>
                        <td>${app.created_at ? new Date(app.created_at).toLocaleDateString('ru-RU') : 'Не указано'}</td>
                        <td><button class="btn btn-secondary" onclick="editApplication(${app.id})">Редактировать</button></td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}


// Редактирование заявки
async function editApplication(id) {
    try {
        const app = await adminAPI.getApplication(id);
        currentApplicationId = id;
        
        document.getElementById('app-customer-name').value = app.customer_name;
        document.getElementById('app-email').value = app.email;
        document.getElementById('app-phone').value = app.phone || '';
        document.getElementById('app-company').value = app.company || '';
        document.getElementById('app-message').value = app.message;
        document.getElementById('app-status').value = app.status;
        document.getElementById('app-notes').value = app.admin_notes || '';
        
        // Показать/скрыть кнопку удаления в зависимости от статуса
        const deleteBtn = document.getElementById('delete-application-btn');
        if (app.status === 'закрытая') {
            deleteBtn.style.display = 'inline-block';
        } else {
            deleteBtn.style.display = 'none';
        }
        
        document.getElementById('application-modal').style.display = 'block';
        
        // Настройка формы
        document.getElementById('application-edit-form').onsubmit = async (e) => {
            e.preventDefault();
            const status = document.getElementById('app-status').value;
            const notes = document.getElementById('app-notes').value;
            
            try {
                await adminAPI.updateApplication(id, { status, admin_notes: notes });
                document.getElementById('app-edit-message').className = 'form-message success';
                document.getElementById('app-edit-message').textContent = 'Заявка обновлена';
                document.getElementById('app-edit-message').style.display = 'block';
                
                // Обновить видимость кнопки удаления после изменения статуса
                const deleteBtn = document.getElementById('delete-application-btn');
                if (status === 'закрытая') {
                    deleteBtn.style.display = 'inline-block';
                } else {
                    deleteBtn.style.display = 'none';
                }
                
                setTimeout(() => {
                    closeApplicationModal();
                    loadApplications();
                }, 1000);
            } catch (error) {
                document.getElementById('app-edit-message').className = 'form-message error';
                document.getElementById('app-edit-message').textContent = `Ошибка: ${error.message}`;
                document.getElementById('app-edit-message').style.display = 'block';
            }
        };
    } catch (error) {
        alert(`Ошибка загрузки заявки: ${error.message}`);
    }
}

function closeApplicationModal() {
    document.getElementById('application-modal').style.display = 'none';
    currentApplicationId = null;
}

// Удаление заявки из модального окна (только для закрытых)
async function deleteApplicationFromModal() {
    if (!currentApplicationId) {
        return;
    }
    
    if (!confirm('Вы уверены, что хотите удалить эту заявку? Это действие нельзя отменить.')) {
        return;
    }
    
    try {
        await adminAPI.deleteApplication(currentApplicationId);
        closeApplicationModal();
        alert('Заявка успешно удалена');
        loadApplications();
    } catch (error) {
        alert(`Ошибка удаления: ${error.message}`);
    }
}


// Выход
function logout() {
    if (confirm('Вы уверены, что хотите выйти?')) {
        removeAuthToken();
        window.location.href = 'index.html';
    }
}

// Переключение секций
function showSection(section) {
    // Скрыть все секции
    document.getElementById('applications-section').style.display = 'none';
    document.getElementById('equipment-section').style.display = 'none';
    document.getElementById('services-section').style.display = 'none';
    
    // Убрать активный класс со всех ссылок
    document.getElementById('nav-applications').classList.remove('active');
    document.getElementById('nav-equipment').classList.remove('active');
    document.getElementById('nav-services').classList.remove('active');
    
    // Показать выбранную секцию
    if (section === 'applications') {
        document.getElementById('applications-section').style.display = 'block';
        document.getElementById('nav-applications').classList.add('active');
    } else if (section === 'equipment') {
        document.getElementById('equipment-section').style.display = 'block';
        document.getElementById('nav-equipment').classList.add('active');
        loadEquipment();
    } else if (section === 'services') {
        document.getElementById('services-section').style.display = 'block';
        document.getElementById('nav-services').classList.add('active');
        loadServices();
    }
}

// Загрузка оборудования
async function loadEquipment() {
    const listDiv = document.getElementById('equipment-list');
    
    listDiv.innerHTML = '<p>Загрузка оборудования...</p>';
    
    try {
        const equipment = await adminAPI.getEquipment();
        
        if (equipment.length === 0) {
            listDiv.innerHTML = '<p>Оборудования пока нет</p>';
            return;
        }
        
        listDiv.innerHTML = `
            <table class="admin-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Название</th>
                        <th>Категория</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody>
                    ${equipment.map(item => `
                        <tr>
                            <td>${item.id}</td>
                            <td>${item.name}</td>
                            <td>${item.category || '-'}</td>
                            <td><button class="btn btn-secondary" onclick="editEquipment(${item.id})">Редактировать характеристики</button></td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        console.error('Ошибка загрузки оборудования:', error);
        listDiv.innerHTML = '<p class="form-message error">Ошибка загрузки оборудования</p>';
    }
}

// Редактирование характеристик оборудования
async function editEquipment(id) {
    currentEquipmentId = id;
    
    const equipment = await adminAPI.getEquipmentItem(id);
    
    document.getElementById('equipment-name').value = equipment.name;
    document.getElementById('equipment-specifications').value = equipment.specifications || '';
    
    document.getElementById('equipment-modal').style.display = 'block';
    
    // Настройка формы
    document.getElementById('equipment-edit-form').onsubmit = async (e) => {
        e.preventDefault();
        const specifications = document.getElementById('equipment-specifications').value;
        
        if (!specifications.trim()) {
            document.getElementById('equipment-edit-message').className = 'form-message error';
            document.getElementById('equipment-edit-message').textContent = 'Характеристики не могут быть пустыми';
            document.getElementById('equipment-edit-message').style.display = 'block';
            return;
        }
        
        try {
            await adminAPI.updateEquipmentSpecifications(id, specifications);
            document.getElementById('equipment-edit-message').className = 'form-message success';
            document.getElementById('equipment-edit-message').textContent = 'Характеристики успешно обновлены';
            document.getElementById('equipment-edit-message').style.display = 'block';
            
            setTimeout(() => {
                closeEquipmentModal();
                loadEquipment();
            }, 1000);
        } catch (error) {
            document.getElementById('equipment-edit-message').className = 'form-message error';
            document.getElementById('equipment-edit-message').textContent = `Ошибка: ${error.message}`;
            document.getElementById('equipment-edit-message').style.display = 'block';
        }
    };
}

function closeEquipmentModal() {
    document.getElementById('equipment-modal').style.display = 'none';
    currentEquipmentId = null;
    document.getElementById('equipment-edit-message').style.display = 'none';
}

// Загрузка услуг
async function loadServices() {
    const listDiv = document.getElementById('services-list');
    
    listDiv.innerHTML = '<p>Загрузка услуг...</p>';
    
    try {
        const services = await adminAPI.getServices();
        
        if (services.length === 0) {
            listDiv.innerHTML = '<p>Услуг пока нет</p>';
            return;
        }
        
        listDiv.innerHTML = `
            <table class="admin-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Название</th>
                        <th>Описание</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody>
                    ${services.map(service => `
                        <tr>
                            <td>${service.id}</td>
                            <td>${service.name}</td>
                            <td style="max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${service.description || '-'}</td>
                            <td><button class="btn btn-secondary" onclick="editService(${service.id})">Редактировать</button></td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        console.error('Ошибка загрузки услуг:', error);
        listDiv.innerHTML = '<p class="form-message error">Ошибка загрузки услуг</p>';
    }
}

// Редактирование услуги
async function editService(id) {
    currentServiceId = id;
    
    const service = await adminAPI.getService(id);
    
    document.getElementById('service-name').value = service.name;
    document.getElementById('service-description').value = service.description || '';
    
    document.getElementById('service-modal').style.display = 'block';
    
    // Настройка формы
    document.getElementById('service-edit-form').onsubmit = async (e) => {
        e.preventDefault();
        const name = document.getElementById('service-name').value;
        const description = document.getElementById('service-description').value;
        
        if (!name.trim()) {
            document.getElementById('service-edit-message').className = 'form-message error';
            document.getElementById('service-edit-message').textContent = 'Название услуги не может быть пустым';
            document.getElementById('service-edit-message').style.display = 'block';
            return;
        }
        
        try {
            await adminAPI.updateService(id, { name, description });
            document.getElementById('service-edit-message').className = 'form-message success';
            document.getElementById('service-edit-message').textContent = 'Услуга успешно обновлена';
            document.getElementById('service-edit-message').style.display = 'block';
            
            setTimeout(() => {
                closeServiceModal();
                loadServices();
            }, 1000);
        } catch (error) {
            document.getElementById('service-edit-message').className = 'form-message error';
            document.getElementById('service-edit-message').textContent = `Ошибка: ${error.message}`;
            document.getElementById('service-edit-message').style.display = 'block';
        }
    };
}

function closeServiceModal() {
    document.getElementById('service-modal').style.display = 'none';
    currentServiceId = null;
    document.getElementById('service-edit-message').style.display = 'none';
}

// Вспомогательные функции
function getStatusText(status) {
    const statuses = {
        'новая': 'Новая',
        'просмотренная': 'Просмотренная',
        'закрытая': 'Закрытая',
        // Поддержка старых статусов для обратной совместимости
        'new': 'Новая',
        'in_progress': 'Просмотренная',
        'completed': 'Закрытая',
        'rejected': 'Закрытая'
    };
    return statuses[status] || status;
}

