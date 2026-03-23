import secrets

# Генерация секретного ключа для JWT
if __name__ == "__main__":
    secret_key = secrets.token_urlsafe(32)
    print(f"\nSECRET_KEY={secret_key}")
    print("\nСкопируйте эту строку в файл .env")
