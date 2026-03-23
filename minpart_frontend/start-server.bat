@echo off
echo Запуск локального сервера для фронтенда...
echo.
echo Фронтенд будет доступен по адресу: http://localhost:8080
echo Убедитесь, что backend запущен на http://localhost:8000
echo.
python -m http.server 8080
pause
