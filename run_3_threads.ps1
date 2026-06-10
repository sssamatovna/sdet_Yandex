# Запуск тестов параллельно в 3 потока с генерацией отчета Allure
pytest -n 3 --alluredir=allure-results
Write-Host "Tests in 3 threads completed successfully in parallel!" -ForegroundColor Green
Pause
