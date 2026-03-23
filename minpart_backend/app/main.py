from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routers import public, applications, admin
from app.database import engine
from app import models

# Создание таблиц (в продакшене используйте Alembic миграции)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ООО «МИНПАРТ» - Веб-сайт",
    description="Корпоративный сайт с административной панелью",
    version="1.0.0"
)

# CORS middleware - должен быть добавлен ПЕРЕД роутерами
# Важно: порядок middleware имеет значение!
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Разрешаем все источники для разработки
    allow_credentials=False,  # Не используем credentials, чтобы можно было использовать "*"
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],  # Явно указываем методы
    allow_headers=["*"],  # Разрешаем все заголовки
    expose_headers=["*"],  # Разрешаем доступ ко всем заголовкам ответа
)

# Статические файлы (для изображений товаров)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Подключение роутеров
app.include_router(public.router)
app.include_router(applications.router)
app.include_router(admin.router)

@app.get("/")
def read_root():
    return {"message": "Веб-сайт ООО «МИНПАРТ» API"}