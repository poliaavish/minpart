Write-Host "Запуск локального сервера для фронтенда..." -ForegroundColor Green
Write-Host ""
Write-Host "Фронтенд будет доступен по адресу: http://localhost:8080" -ForegroundColor Yellow
Write-Host "Убедитесь, что backend запущен на http://localhost:8000" -ForegroundColor Yellow
Write-Host ""
Write-Host "Для остановки сервера нажмите Ctrl+C" -ForegroundColor Cyan
Write-Host ""

python -m http.server 8080
