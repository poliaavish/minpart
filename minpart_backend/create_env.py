"""
Скрипт для создания файла .env с правильной кодировкой UTF-8
"""
import os
import sys

def create_env_file():
    """Создает файл .env с шаблоном"""
    env_path = ".env"
    
    # Проверяем, существует ли уже файл
    if os.path.exists(env_path):
        response = input(f"Файл {env_path} уже существует. Перезаписать? (y/n): ")
        if response.lower() != 'y':
            print("Отменено.")
            return
    
    # Шаблон .env файла
    env_template = """# База данных
DATABASE_URL=postgresql://username:password@localhost:5432/minpart_db

# JWT токены
SECRET_KEY=your-secret-key-here-minimum-32-characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Администратор
ADMIN_USERNAME=admin
ADMIN_HASHED_PASSWORD=your-hashed-password-here

# Email (для отправки уведомлений о заявках)
# Для mail.ru/bk.ru используйте:
SMTP_HOST=smtp.mail.ru
SMTP_PORT=465
SMTP_USE_SSL=true
SMTP_USER=your-email@mail.ru
SMTP_PASSWORD=your-app-password
NOTIFICATION_EMAIL=p.ardasheva@bk.ru
"""
    
    try:
        # Создаем файл с кодировкой UTF-8
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write(env_template)
        
        print(f"✓ Файл {env_path} успешно создан с кодировкой UTF-8")
        print(f"\nТеперь откройте файл {env_path} и заполните следующие значения:")
        print("  1. DATABASE_URL - строка подключения к PostgreSQL")
        print("  2. SECRET_KEY - сгенерируйте через: python generate_secret_key.py")
        print("  3. ADMIN_HASHED_PASSWORD - сгенерируйте через: python create_admin.py")
        print("\nОстальные параметры (Email) опциональны.")
        
    except Exception as e:
        print(f"Ошибка при создании файла: {e}")
        sys.exit(1)

if __name__ == "__main__":
    create_env_file()
