try:
    import bcrypt
    USE_BCRYPT_DIRECT = True
except ImportError:
    USE_BCRYPT_DIRECT = False
    try:
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    except Exception as e:
        print(f"Ошибка: Не удалось импортировать bcrypt или passlib: {e}")
        print("Установите зависимости: pip install bcrypt или pip install passlib[bcrypt]")
        exit(1)

def get_password_hash(password: str) -> str:
    """Генерация хеша пароля с использованием bcrypt"""
    if USE_BCRYPT_DIRECT:
        # Используем bcrypt напрямую (более надежно)
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    else:
        # Используем passlib как fallback
        return pwd_context.hash(password)

# Генерация хеша пароля для предустановленного администратора
if __name__ == "__main__":
    try:
        password = input("Введите пароль для администратора: ")
        if not password:
            print("Ошибка: Пароль не может быть пустым")
            exit(1)
        hashed_password = get_password_hash(password)
        print(f"\nADMIN_HASHED_PASSWORD={hashed_password}")
        print("\nСкопируйте эту строку в файл .env")
    except Exception as e:
        print(f"\nОшибка при генерации хеша: {e}")
        print("\nПопробуйте:")
        print("1. Переустановить bcrypt: pip install --upgrade bcrypt")
        print("2. Или переустановить passlib: pip install --upgrade 'passlib[bcrypt]'")
        exit(1)