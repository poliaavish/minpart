# Инструкция по запуску проекта ООО «МИНПАРТ»

Полная инструкция по запуску Backend и Frontend частей проекта.

## Быстрый старт

### 1. Запуск Backend (API сервер)

Откройте **первый терминал**:

```powershell
# Из корня проекта (d:\Institute\ВКР\minpart)
.\venv\Scripts\Activate.ps1
cd minpart_backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend будет доступен на: **http://localhost:8000**

**Проверка:** Откройте в браузере `http://localhost:8000` - должно появиться:
```json
{"message": "Веб-сайт ООО «МИНПАРТ» API"}
```

### 2. Запуск Frontend (веб-сайт)

Откройте **второй терминал** (новое окно PowerShell):

```powershell
# Из корня проекта
cd minpart_frontend
python -m http.server 8080
```

**Или используйте готовые скрипты:**

Windows PowerShell:
```powershell
cd minpart_frontend
.\start-server.ps1
```

Windows CMD:
```powershell
cd minpart_frontend
start-server.bat
```

Frontend будет доступен на: **http://localhost:8080**

### 3. Откройте сайт в браузере

Перейдите по адресу: **http://localhost:8080**

## Подробная инструкция

### Предварительные требования

1. **Python 3.11+** установлен
2. **PostgreSQL** установлен и запущен
3. **Виртуальное окружение** создано (в корне проекта)
4. **База данных** настроена (см. `minpart_backend/README.md`)

### Настройка перед первым запуском

#### Шаг 1: Настройка базы данных

```bash
# 1. Создайте базу данных
createdb minpart_db

# 2. Создайте пользователя (если еще не создан)
psql -U postgres -c "CREATE USER minpart_user WITH PASSWORD 'ваш_пароль';"
psql -U postgres -c "GRANT CONNECT ON DATABASE minpart_db TO minpart_user;"

# 3. Выдайте права (от имени postgres)
psql -U postgres -d minpart_db -f minpart_backend/grant_permissions_simple.sql

# 4. Создайте таблицы для оборудования и услуг (от имени minpart_user, опционально)
psql -U minpart_user -d minpart_db -f minpart_backend/create_equipment_table.sql
psql -U minpart_user -d minpart_db -f minpart_backend/create_services_table.sql
```

#### Шаг 2: Настройка .env файла

Создайте файл `minpart_backend/.env`:

```env
DATABASE_URL=postgresql://minpart_user:ваш_пароль@localhost:5432/minpart_db
SECRET_KEY=сгенерируйте_через_generate_secret_key.py
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ADMIN_USERNAME=admin
ADMIN_HASHED_PASSWORD=сгенерируйте_через_create_admin.py
```

**Генерация значений:**
```powershell
cd minpart_backend

# Генерация SECRET_KEY
python generate_secret_key.py

# Генерация ADMIN_HASHED_PASSWORD
python create_admin.py
```

#### Шаг 3: Установка зависимостей

```powershell
# Активируйте виртуальное окружение
.\venv\Scripts\Activate.ps1

# Установите зависимости
cd minpart_backend
pip install -r requirements.txt
```

### Запуск проекта

#### Вариант 1: Два отдельных терминала (рекомендуется)

**Терминал 1 - Backend:**
```powershell
.\venv\Scripts\Activate.ps1
cd minpart_backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Терминал 2 - Frontend:**
```powershell
cd minpart_frontend
python -m http.server 8080
```

#### Вариант 2: Один терминал с фоновыми процессами (Windows PowerShell)

```powershell
# Запуск Backend в фоне
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .\venv\Scripts\Activate.ps1; cd minpart_backend; uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"

# Запуск Frontend в фоне
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\minpart_frontend'; python -m http.server 8080"
```

## Проверка работы

### Backend API

1. **Корневой endpoint:** http://localhost:8000
   - Должно вернуть: `{"message": "Веб-сайт ООО «МИНПАРТ» API"}`

2. **API документация:** http://localhost:8000/docs
   - Swagger UI с интерактивной документацией

3. **ReDoc:** http://localhost:8000/redoc
   - Альтернативная документация

### Frontend сайт

1. **Главная страница:** http://localhost:8080
   - Должна открыться главная страница сайта

2. **Административная панель:** http://localhost:8080/admin.html
   - Вход: используйте `ADMIN_USERNAME` и пароль из `create_admin.py`

3. **Другие страницы:**
   - О компании: http://localhost:8080/about.html
   - Каталог: http://localhost:8080/products.html
   - Контакты: http://localhost:8080/contacts.html

## Структура проекта

```
minpart/
├── venv/                    # Виртуальное окружение Python
├── minpart_backend/         # Backend (FastAPI)
│   ├── app/                 # Код приложения
│   ├── .env                 # Конфигурация (создать)
│   └── ...
├── minpart_frontend/        # Frontend (HTML/CSS/JS)
│   ├── index.html           # Главная страница
│   ├── admin.html           # Админ-панель
│   └── ...
└── START_PROJECT.md         # Этот файл
```

## Полезные ссылки

- **Backend API:** http://localhost:8000
- **API документация:** http://localhost:8000/docs
- **Frontend сайт:** http://localhost:8080
- **Админ-панель:** http://localhost:8080/admin.html

## Решение проблем

### Backend не запускается

1. Проверьте, что виртуальное окружение активировано
2. Проверьте, что все зависимости установлены: `pip install -r requirements.txt`
3. Проверьте файл `.env` - он должен быть в кодировке UTF-8
4. Проверьте подключение к базе данных
5. См. подробности в `minpart_backend/README.md`

### Frontend не подключается к Backend

1. Убедитесь, что Backend запущен на `http://localhost:8000`
2. Проверьте, что Frontend открывается через `http://localhost:8080`, а не через `file://`
3. Проверьте консоль браузера (F12) на наличие ошибок CORS
4. Проверьте, что в `minpart_frontend/js/api.js` указан правильный `API_BASE_URL`

### Порт занят

**Backend (порт 8000):**
```powershell
# Используйте другой порт
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
# И обновите API_BASE_URL в minpart_frontend/js/api.js
```

**Frontend (порт 8080):**
```powershell
# Используйте другой порт
python -m http.server 8081
# Затем откройте http://localhost:8081
```

## Остановка серверов

- **Backend:** Нажмите `Ctrl+C` в терминале с Backend
- **Frontend:** Нажмите `Ctrl+C` в терминале с Frontend

## Дополнительная документация

- **Backend:** `minpart_backend/README.md` - полная документация Backend
- **Backend (быстрый старт):** `minpart_backend/QUICK_START.md` - краткая инструкция
- **Frontend:** `minpart_frontend/README.md` - документация Frontend
- **Оборудование и услуги:** `minpart_backend/EQUIPMENT_AND_SERVICES_SETUP.md` - настройка оборудования и услуг
