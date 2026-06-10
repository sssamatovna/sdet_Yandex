import allure
import pytest
from jsonschema import validate
from jsonschema.exceptions import ValidationError

# Импортируем нашу JSON-схему из правильного места по SRP
from api.schemas.disk_schemas import RESOURCES_FOLDER_SCHEMA
from helpers.allure_helpers import attach_api_response, attach_validation_result


@allure.epic("Yandex Disk API")
@allure.feature("Валидация API (JSON Schema)")
@allure.story("Получение метаинформации о ресурсах")
@allure.title("TC-D7-01: Проверка схемы ответа GET /resources")
@allure.description(
    "Валидация структуры JSON-ответа при запросе информации о папке "
    "с вложенными файлами. Проверка обязательных полей и типов данных."
)
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("contract", "schema", "validation")
def test_d7_get_resources_schema(yandex_client, unique_folder_name):
    # Подготовка тестовых данных
    folder_path = f"schema_test_{unique_folder_name}"
    file_content = "test content"
    disk_file_path = f"{folder_path}/test_file.txt"

    with allure.step("Предусловие: Создаем папку с файлом, чтобы ответ не был пустым"):
        # Создаем папку
        yandex_client.create_folder(folder_path)

        # Загружаем файл (сначала берем ссылку, затем пушим контент)
        link_res = yandex_client.get_upload_link(disk_file_path)
        upload_url = link_res.json().get("href")
        upload_response = yandex_client.upload_file(upload_url, file_content)
        attach_api_response(upload_response, expected_status=201)

    try:
        with allure.step("Шаг 1. Отправить запрос и получить информацию о папке (список файлов)"):
            response = yandex_client.get_resource_meta(folder_path)
            attach_api_response(response, expected_status=200)

        with allure.step("Ожидаемые результаты: Шаг 1. Код ответа: 200 OK"):
            assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"

        with allure.step("Шаг 2. Валидация схемы: проверяем, что ответ соответствует RESOURCES_FOLDER_SCHEMA"):
            response_json = response.json()

            try:
                # Нативная валидация структуры
                validate(instance=response_json, schema=RESOURCES_FOLDER_SCHEMA)
                schema_validation_passed = True
                error_message = ""
            except ValidationError as e:
                schema_validation_passed = False
                error_message = e.message

            # Красиво рапортуем в Allure-отчет
            status_str = "Passed" if schema_validation_passed else "Failed"
            attach_validation_result("JSON Schema Validation", "Passed", status_str)

        with allure.step("Ожидаемые результаты: Шаг 2. Тело ответа полностью валидно и соответствует JSON Schema"):
            assert schema_validation_passed, f"JSON Schema validation failed! Error: {error_message}"

    finally:
        with allure.step("Постусловие: Удалить тестовую папку"):
            yandex_client.delete_folder(folder_path)