import allure
from config import settings
from helpers.allure_helpers import attach_api_response, attach_validation_result

# Импортируем наши Pydantic-модели
from api.yandex_client import ResourceCopySuccess, ResourceErrorResponse, ResourceDownloadLink


@allure.epic("Yandex Disk API")
@allure.feature("Управление файлами и копированием")
@allure.story("Копирование файлов")
@allure.title("ТС-03 Загрузка и копирование файла")
@allure.description("Автоматизация Тест-кейса №3")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("regression", "files", "copy")
def test_tc3_upload_and_copy_file(yandex_client, unique_folder_name):
    # Подготовка уникальных имен для изоляции тестов
    input_folder = f"input_{unique_folder_name}"
    output_folder = f"output_{unique_folder_name}"

    with allure.step("Предусловие: Создать папки \"input_data\" и \"output_data\""):
        yandex_client.create_folder(input_folder)
        yandex_client.create_folder(output_folder)

    input_file_path = f"{input_folder}/data.txt"
    output_file_path = f"{output_folder}/data.txt"

    try:
        with allure.step(
                "Шаг 1. Сгенерировать текстовый файл \"data.txt\" с данными: username=SDET, password=secret_key"):
            file_content = "username=SDET\npassword=secret_key"

        with allure.step("Шаг 2. Загрузить файл в папку \"input_data\" запросом по адресу /v1/disk/resources/upload"):
            # Сначала получаем ссылку для загрузки
            link_res = yandex_client.get_upload_link(input_file_path)
            assert link_res.status_code == 200
            upload_url = link_res.json().get("href")

            # Сама загрузка файла
            upload_res = yandex_client.upload_file(upload_url, file_content)
            attach_api_response(upload_res, expected_status=201)

        with allure.step("Ожидаемые результаты: Шаг 2. код ответа: 200 OK"):
            # Проверяем успешность загрузки (допускаем 201 Created для новых файлов на Яндексе)
            assert upload_res.status_code in [200,
                                              201], f"Ожидался успешный статус загрузки, получен {upload_res.status_code}"

        with allure.step(
                "Шаг 3. Скопировать \"data.txt\" из \"input_data\" в \"output_data\" POST запросом по адресу /v1/disk/resources/copy"):
            copy_res = yandex_client.copy_resource(input_file_path, output_file_path)
            attach_api_response(copy_res, expected_status=201)

        with allure.step(
                "Ожидаемые результаты: Шаг 3. код ответа: 201 CREATED. тело ответа содержит: \"name\" \"mime_type\" \"media_type\""):
            assert copy_res.status_code in [201, 202], f"Ожидался статус 201/202, получен {copy_res.status_code}"

            # Запрашиваем метаданные созданного ресурса для честной валидации тела ответа
            meta_res = yandex_client.get_resource_meta(output_file_path)
            assert meta_res.status_code == 200

            # Валидация схемы через Pydantic
            parsed_copy_data = ResourceCopySuccess(**meta_res.json())
            attach_validation_result("File Name", "data.txt", parsed_copy_data.name)
            assert parsed_copy_data.name == "data.txt"
            assert parsed_copy_data.mime_type is not None, "mime_type отсутствует"
            assert parsed_copy_data.media_type is not None, "media_type отсутствует"

        with allure.step("Шаг 4. Повторить шаг 3"):
            duplicate_copy_res = yandex_client.copy_resource(input_file_path, output_file_path)
            attach_api_response(duplicate_copy_res, expected_status=409)

        with allure.step(
                "Ожидаемые результаты: Шаг 4. код ответа: 409 CONFLICT. тело ответа содержит: \"error\" \"description\" \"message\""):
            assert duplicate_copy_res.status_code == 409, f"Ожидался 409 Conflict, получен {duplicate_copy_res.status_code}"
            parsed_error_data = ResourceErrorResponse(**duplicate_copy_res.json())
            assert parsed_error_data.error is not None, "Поле 'error' отсутствует"
            assert parsed_error_data.message is not None, "Поле 'message' отсутствует"

    finally:
        with allure.step("Постусловие: Удалить папки \"input_data\", \"output_data\""):
            yandex_client.delete_folder(input_folder)
            yandex_client.delete_folder(output_folder)


@allure.epic("Yandex Disk API")
@allure.feature("Управление файлами и копированием")
@allure.story("Скачивание файлов")
@allure.title("ТС-04 Скачивание текстового файла")
@allure.description("Автоматизация Тест-кейса №4")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("regression", "files", "download")
def test_tc4_download_text_file(yandex_client, unique_folder_name):
    sdet_folder = f"sdet_{unique_folder_name}"
    disk_file_path = f"{sdet_folder}/data.txt"
    file_content = "username=SDET\npassword=secret_key"

    with allure.step(
            "Предусловие: 1. Сгенерировать текстовый файл \"data.txt\" с данными: username=SDET, password=secret_key"):
        pass  # Подготовлено в переменной file_content

    with allure.step("Предусловие: 2. Загрузить файл на диск в папку \"sdet_data\""):
        yandex_client.create_folder(sdet_folder)
        link_res = yandex_client.get_upload_link(disk_file_path)
        upload_url = link_res.json().get("href")
        yandex_client.upload_file(upload_url, file_content)

    try:
        with allure.step(
                "Шаг 1. Получить ссылку на скачивание файла \"data.txt\" GET запросом по адресу /v1/disk/resources/download"):
            download_res = yandex_client.get_download_link(disk_file_path)
            attach_api_response(download_res, expected_status=200)

        with allure.step(
                "Ожидаемые результаты: Шаг 1. код ответа: 200 OK. в теле ответа в поле \"href\" содержится ссылка на файл"):
            assert download_res.status_code == 200, f"Ожидался 200, получен {download_res.status_code}"
            parsed_download_data = ResourceDownloadLink(**download_res.json())
            assert parsed_download_data.href.startswith("https://"), "Поле href не содержит валидную ссылку"

        with allure.step("Шаг 2. Скачать файл и сравнить с данными сгенерированного ранее файла"):
            actual_file_res = yandex_client.download_file(parsed_download_data.href)
            attach_api_response(actual_file_res, expected_status=200)

        with allure.step("Ожидаемые результаты: Шаг 2. Содержимое скачанного файла полностью совпадает с исходным"):
            assert actual_file_res.status_code == 200, f"Ожидался 200, получен {actual_file_res.status_code}"
            attach_validation_result("File Content", file_content, actual_file_res.text)
            assert actual_file_res.text == file_content, "Содержимое файлов различается!"

    finally:
        with allure.step("Постусловие: Удалить папку \"sdet_data\""):
            yandex_client.delete_folder(sdet_folder)