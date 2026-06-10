# Запуск тестов в один поток с генерацией отчета Allure
pytest -n 0 --alluredir=allure-results
Write-Host "Tests in 1 thread completed successfully!" -ForegroundColor Green
Pause