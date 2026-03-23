// Конфигурация API
const API_BASE_URL = 'http://localhost:8000';

// Функция для получения токена из localStorage
function getAuthToken() {
    return localStorage.getItem('admin_token');
}

// Функция для сохранения токена
function saveAuthToken(token) {
    localStorage.setItem('admin_token', token);
}

// Функция для удаления токена
function removeAuthToken() {
    localStorage.removeItem('admin_token');
}

// Базовая функция для запросов к API
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const token = getAuthToken();
    
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };

    if (token) {
        defaultOptions.headers['Authorization'] = `Bearer ${token}`;
    }

    const config = {
        ...defaultOptions,
        ...options,
        headers: {
            ...defaultOptions.headers,
            ...options.headers,
        },
    };

    try {
        const response = await fetch(url, config);
        
        if (!response.ok) {
            let errorDetail = 'Ошибка при выполнении запроса';
            try {
                const errorData = await response.json();
                errorDetail = errorData.detail || errorData.message || JSON.stringify(errorData);
            } catch (e) {
                errorDetail = await response.text() || `HTTP ${response.status}: ${response.statusText}`;
            }
            
            if (response.status === 401) {
                removeAuthToken();
                if (window.location.pathname.includes('admin.html')) {
                    window.location.reload();
                } else {
                    window.location.href = 'admin.html';
                }
                throw new Error('Сессия истекла. Пожалуйста, войдите снова.');
            }
            
            throw new Error(errorDetail);
        }

        return await response.json();
    } catch (error) {
        if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
            throw new Error('Не удалось подключиться к серверу. Убедитесь, что backend запущен на http://localhost:8000');
        }
        throw error;
    }
}

// Публичные API
const publicAPI = {
    // Создать заявку
    createApplication: (data) => apiRequest('/applications', {
        method: 'POST',
        body: JSON.stringify(data),
    }),
    // Получить список оборудования
    getEquipment: (category = null) => {
        const url = category ? `/equipment?category=${encodeURIComponent(category)}` : '/equipment';
        return apiRequest(url);
    },
    // Получить список услуг
    getServices: () => apiRequest('/services'),
};

// Административные API
const adminAPI = {
    // Вход
    login: (username, password) => {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);
        formData.append('grant_type', 'password');
        
        return fetch(`${API_BASE_URL}/admin/token`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData,
        }).then(async (response) => {
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Ошибка входа');
            }
            return response.json();
        });
    },
    
    // Получить список заявок
    getApplications: () => apiRequest('/admin/applications'),
    
    // Получить детали заявки
    getApplication: (id) => apiRequest(`/admin/applications/${id}`),
    
    // Обновить заявку
    updateApplication: (id, data) => apiRequest(`/admin/applications/${id}`, {
        method: 'PATCH',
        body: JSON.stringify(data),
    }),
    
    // Удалить заявку (только закрытые)
    deleteApplication: (id) => apiRequest(`/admin/applications/${id}`, {
        method: 'DELETE',
    }),
    
    // Получить список оборудования
    getEquipment: () => apiRequest('/admin/equipment'),
    
    // Получить оборудование по ID
    getEquipmentItem: (id) => apiRequest(`/admin/equipment/${id}`),
    
    // Обновить характеристики оборудования (только характеристики, без категории и описания)
    updateEquipmentSpecifications: (id, specifications) => apiRequest(`/admin/equipment/${id}/specifications`, {
        method: 'PATCH',
        body: JSON.stringify({ specifications }),
    }),
    
    // Получить список услуг
    getServices: () => apiRequest('/admin/services'),
    
    // Получить услугу по ID
    getService: (id) => apiRequest(`/admin/services/${id}`),
    
    // Обновить услугу
    updateService: (id, data) => apiRequest(`/admin/services/${id}`, {
        method: 'PATCH',
        body: JSON.stringify(data),
    }),
};
