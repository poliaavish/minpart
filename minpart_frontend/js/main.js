// Загрузка данных при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    // Загрузить информацию о компании (статическая)
    loadCompanyInfo();
    
    // Загрузить товары для превью (статические)
    loadProductsPreview();
    
    // Загрузить контакты для подвала (статические)
    loadContacts();
    
    // Настроить форму заявки
    setupApplicationForm();
});

// Загрузка информации о компании (статическая)
function loadCompanyInfo() {
    const info = getCompanyInfo('about');
    const aboutContent = document.getElementById('about-content');
    if (!aboutContent) {
        // Элемент не найден на этой странице - это нормально
        return;
    }
    if (info && info.content) {
        aboutContent.innerHTML = `<div style="text-align: left; max-width: 900px; margin: 0 auto; white-space: pre-line; line-height: 1.8;">${info.content}</div>`;
    } else {
        aboutContent.innerHTML = '<p>ООО «МИНПАРТ» - надежный поставщик запасных частей и оборудования для горно-обогатительной промышленности.</p>';
    }
}

// Загрузка товаров для превью (статические)
function loadProductsPreview() {
    const products = getAllProducts().slice(0, 6); // Показываем только первые 6
    const productsPreview = document.getElementById('products-preview');
    
    if (products.length > 0) {
        productsPreview.innerHTML = products.map(product => `
            <div class="product-card">
                <img src="${product.image_url || 'images/placeholder.jpg'}" alt="${product.name}" class="product-image" onerror="this.src='images/placeholder.jpg'">
                <div class="product-info">
                    <h3 class="product-name">${product.name}</h3>
                    ${product.category ? `<span class="product-category">${product.category}</span>` : ''}
                    <p class="product-description">${product.description || ''}</p>
                    <a href="products.html#product-${product.id}" class="btn btn-secondary" style="width: 100%; text-align: center; display: block;">Подробнее</a>
                </div>
            </div>
        `).join('');
    } else {
        productsPreview.innerHTML = '<p>Товары временно недоступны</p>';
    }
}

// Загрузка контактов для подвала (статические)
function loadContacts() {
    const info = getCompanyInfo('contacts');
    
    // Для старого формата футера
    const footerContacts = document.getElementById('footer-contacts');
    if (footerContacts) {
        if (info && info.content) {
            footerContacts.innerHTML = `<div style="white-space: pre-line;">${info.content}</div>`;
        } else {
            footerContacts.innerHTML = '<p>Контакты временно недоступны</p>';
        }
    }
    
    // Для нового формата футера
    const footerAddress = document.getElementById('footer-address');
    if (footerAddress && info && info.content) {
        // Парсим адрес из контента
        const lines = info.content.split('\n');
        const addressLine = lines.find(line => line.includes('Адрес:'));
        if (addressLine) {
            footerAddress.textContent = addressLine.replace('Адрес:', '').trim();
        } else {
            footerAddress.textContent = 'Адрес загружается...';
        }
    }
}

// Настройка формы заявки
function setupApplicationForm() {
    const form = document.getElementById('application-form');
    if (!form) return; // Если форма не найдена, выходим
    
    const messageDiv = document.getElementById('form-message');
    
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const formData = {
            customer_name: document.getElementById('customer_name').value,
            email: document.getElementById('email').value,
            phone: document.getElementById('phone').value || null,
            company: document.getElementById('company').value || null,
            message: document.getElementById('message').value,
        };
        
        try {
            messageDiv.className = 'form-message';
            messageDiv.style.display = 'none';
            
            await publicAPI.createApplication(formData);
            
            messageDiv.className = 'form-message success';
            messageDiv.textContent = 'Заявка успешно отправлена! Мы свяжемся с вами в ближайшее время.';
            messageDiv.style.display = 'block';
            
            form.reset();
        } catch (error) {
            messageDiv.className = 'form-message error';
            messageDiv.textContent = `Ошибка: ${error.message}`;
            messageDiv.style.display = 'block';
        }
    });
}

