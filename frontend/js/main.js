// Конфигурация API
const API_BASE_URL = '/api';

// Глобальные переменные
let currentUser = null;
let authToken = localStorage.getItem('authToken');

// DOM элементы
const catalogLink = document.getElementById('catalog-link');
const loginLink = document.getElementById('login-link');
const registerLink = document.getElementById('register-link');
const ordersLink = document.getElementById('orders-link');
const logoutLink = document.getElementById('logout-link');
const contentDiv = document.getElementById('content');

// Формы
const loginForm = document.getElementById('login-form');
const registerForm = document.getElementById('register-form');

// Инициализация приложения
document.addEventListener('DOMContentLoaded', function() {
    // Проверяем токен при загрузке
    if (authToken) {
        validateToken();
    } else {
        showSection('catalog-section');
    }

    // Обработчики навигации
    catalogLink.addEventListener('click', (e) => {
        e.preventDefault();
        showSection('catalog-section');
        loadProducts();
    });

    loginLink.addEventListener('click', (e) => {
        e.preventDefault();
        showSection('login-section');
    });

    registerLink.addEventListener('click', (e) => {
        e.preventDefault();
        showSection('register-section');
    });

    ordersLink.addEventListener('click', (e) => {
        e.preventDefault();
        showSection('orders-section');
        loadUserOrders();
    });

    logoutLink.addEventListener('click', (e) => {
        e.preventDefault();
        logout();
    });

    // Обработчики форм
    loginForm.addEventListener('submit', handleLogin);
    registerForm.addEventListener('submit', handleRegister);

    // Обработчики для переключения между формами
    document.getElementById('show-register-from-login').addEventListener('click', (e) => {
        e.preventDefault();
        showSection('register-section');
    });

    document.getElementById('show-login-from-register').addEventListener('click', (e) => {
        e.preventDefault();
        showSection('login-section');
    });

    // Загружаем продукты при первом отображении каталога
    loadProducts();
});

// Функция для показа секции
function showSection(sectionId) {
    // Скрываем все секции
    document.querySelectorAll('.section').forEach(section => {
        section.style.display = 'none';
    });
    
    // Показываем нужную секцию
    document.getElementById(sectionId).style.display = 'block';
}

// Функция для показа/скрытия ссылок навигации в зависимости от состояния авторизации
function updateNavigation() {
    if (authToken && currentUser) {
        loginLink.style.display = 'none';
        registerLink.style.display = 'none';
        ordersLink.style.display = 'inline';
        logoutLink.style.display = 'inline';
    } else {
        loginLink.style.display = 'inline';
        registerLink.style.display = 'inline';
        ordersLink.style.display = 'none';
        logoutLink.style.display = 'none';
    }
}

// Функция для валидации токена
async function validateToken() {
    try {
        const response = await fetch(`${API_BASE_URL}/auth/me`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            const userData = await response.json();
            currentUser = userData;
            updateNavigation();
        } else {
            // Токен недействителен, очищаем его
            localStorage.removeItem('authToken');
            authToken = null;
            currentUser = null;
            updateNavigation();
        }
    } catch (error) {
        console.error('Ошибка при валидации токена:', error);
        localStorage.removeItem('authToken');
        authToken = null;
        currentUser = null;
        updateNavigation();
    }
}

// Функция для логина
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            authToken = data.access_token;
            localStorage.setItem('authToken', authToken);
            await validateToken();
            showSection('catalog-section');
            loadProducts();
        } else {
            alert(data.detail || 'Ошибка при входе');
        }
    } catch (error) {
        console.error('Ошибка при входе:', error);
        alert('Ошибка при входе');
    }
}

// Функция для регистрации
async function handleRegister(e) {
    e.preventDefault();
    
    const fullname = document.getElementById('register-fullname').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                email, 
                password,
                full_name: fullname 
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('Регистрация прошла успешно! Теперь вы можете войти.');
            showSection('login-section');
        } else {
            alert(data.detail || 'Ошибка при регистрации');
        }
    } catch (error) {
        console.error('Ошибка при регистрации:', error);
        alert('Ошибка при регистрации');
    }
}

// Функция для выхода
function logout() {
    localStorage.removeItem('authToken');
    authToken = null;
    currentUser = null;
    updateNavigation();
    showSection('catalog-section');
    loadProducts();
}

// Функция для загрузки продуктов
async function loadProducts() {
    try {
        const response = await fetch(`${API_BASE_URL}/products`);
        
        if (response.ok) {
            const products = await response.json();
            displayProducts(products);
        } else {
            console.error('Ошибка при загрузке продуктов:', response.statusText);
        }
    } catch (error) {
        console.error('Ошибка при загрузке продуктов:', error);
    }
}

// Функция для отображения продуктов
function displayProducts(products) {
    const container = document.getElementById('products-container');
    container.innerHTML = '';
    
    products.forEach(product => {
        const productCard = document.createElement('div');
        productCard.className = 'product-card';
        productCard.innerHTML = `
            <h3>${product.name}</h3>
            <p>${product.description || ''}</p>
            <div class="price">${product.price} руб.</div>
            <button onclick="showProductDetail(${product.id})">Подробнее</button>
        `;
        container.appendChild(productCard);
    });
}

// Функция для отображения деталей продукта
async function showProductDetail(productId) {
    try {
        const response = await fetch(`${API_BASE_URL}/products/${productId}`);
        
        if (response.ok) {
            const product = await response.json();
            
            // Проверяем наличие на складе
            const stockResponse = await fetch(`${API_BASE_URL}/products/${productId}/stock`);
            let stock = 0;
            if (stockResponse.ok) {
                const stockData = await stockResponse.json();
                stock = stockData.quantity;
            }
            
            const productDetailContent = document.getElementById('product-detail-content');
            productDetailContent.innerHTML = `
                <h2>${product.name}</h2>
                <p><strong>Описание:</strong> ${product.description || 'Нет описания'}</p>
                <p><strong>Цена:</strong> ${product.price} руб.</p>
                <p><strong>Артикул:</strong> ${product.sku}</p>
                <p><strong>Наличие:</strong> ${stock > 0 ? `В наличии: ${stock} шт.` : 'Нет в наличии'}</p>
                <button onclick="showSection('catalog-section')">Назад к каталогу</button>
            `;
            
            showSection('product-detail-section');
        } else {
            console.error('Ошибка при загрузке деталей продукта:', response.statusText);
        }
    } catch (error) {
        console.error('Ошибка при загрузке деталей продукта:', error);
    }
}

// Функция для загрузки заказов пользователя
async function loadUserOrders() {
    if (!authToken) {
        alert('Для просмотра заказов необходимо войти в систему');
        showSection('login-section');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/orders`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            const orders = await response.json();
            displayOrders(orders);
        } else {
            console.error('Ошибка при загрузке заказов:', response.statusText);
        }
    } catch (error) {
        console.error('Ошибка при загрузке заказов:', error);
    }
}

// Функция для отображения заказов
function displayOrders(orders) {
    const container = document.getElementById('orders-container');
    container.innerHTML = '';
    
    if (orders.length === 0) {
        container.innerHTML = '<p>У вас пока нет заказов</p>';
        return;
    }
    
    orders.forEach(order => {
        const orderCard = document.createElement('div');
        orderCard.className = 'order-card';
        
        // Определяем класс статуса
        let statusClass = '';
        switch(order.status) {
            case 'created':
                statusClass = 'status-created';
                break;
            case 'paid':
                statusClass = 'status-paid';
                break;
            case 'cancelled':
                statusClass = 'status-cancelled';
                break;
            default:
                statusClass = 'status-created';
        }
        
        orderCard.innerHTML = `
            <h3>Заказ #${order.id}</h3>
            <p><strong>Дата:</strong> ${new Date(order.created_at).toLocaleString('ru-RU')}</p>
            <p><strong>Статус:</strong> <span class="order-status ${statusClass}">${order.status}</span></p>
            <p><strong>Сумма:</strong> ${order.total_amount} руб.</p>
            <p><strong>Оплата:</strong> ${order.payment_status}</p>
        `;
        container.appendChild(orderCard);
    });
}