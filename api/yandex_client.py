import logging
import allure
import requests
from pydantic import BaseModel, Field, ConfigDict
from config import settings

logger = logging.getLogger(__name__)


# =====================================================================
# 1. СТРОКОВЫЕ ШАБЛОНЫ ЭНДПОИНТОВ (Устранение хардкода по ТЗ D4)
# =====================================================================
class YandexDiskEndpoints:
    DISK_ROOT = "/v1/disk/"
    RESOURCES = "/v1/disk/resources"
    RESTORE = "/v1/disk/trash/resources/restore"

class ResourceCopySuccess(BaseModel):
    name: str
    mime_type: str = Field(alias="mime_type")
    media_type: str = Field(alias="media_type")

    # Новый формат для Pydantic v2 вместо class Config
    model_config = ConfigDict(populate_by_name=True)

class ResourceErrorResponse(BaseModel):
    error: str
    message: str
    description: str

class ResourceDownloadLink(BaseModel):
    href: str
    method: str

# =====================================================================
# 2. PYDANTIC МОДЕЛИ ВАЛИДАЦИИ (Защита от Bad practices)
# =====================================================================
class UserSchema(BaseModel):
    login: str
    display_name: str


class DiskResponseSchema(BaseModel):
    """Схема для информации о диске"""
    user: UserSchema
    total_space: int = Field(default=0)
    used_space: int = Field(default=0)


class FolderLinkSchema(BaseModel):
    """Схема для успешных ответов (201 Created) при создании/восстановлении"""
    href: str
    method: str
    templated: bool = Field(default=False)


class ErrorResponseSchema(BaseModel):
    """Схема для валидации любых ошибок API (401, 404, 409)"""
    error: str
    description: str
    message: str


# =====================================================================
# 3. API-КЛИЕНТ
# =====================================================================
class YandexDiskClient:
    def __init__(self, token=None):
        self.base_url = settings.base_url
        self.session = requests.Session()

        if token:
            self.session.headers.update({"Authorization": f"OAuth {token}"})

    def _send_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        logger.info(f"Request: {method} {url} | Params: {kwargs.get('params')}")

        with allure.step(f"{method} {endpoint}"):
            response = self.session.request(method, url, **kwargs)
            return response

    @allure.step("Получить ссылку на загрузку файла")
    def get_upload_link(self, disk_path: str) -> requests.Response:
        """GET /v1/disk/resources/upload"""
        return self._send_request(
            method="GET",
            endpoint=f"{YandexDiskEndpoints.RESOURCES}/upload",
            params={"path": disk_path, "overwrite": "true"}
        )

    @allure.step("Загрузить файл по ссылке")
    def upload_file(self, upload_url: str, file_content: str) -> requests.Response:
        """PUT запрос на внешний URL Яндекса (выполняется без базового метода авторизации Диска)"""
        return requests.put(upload_url, data=file_content.encode('utf-8'))

    @allure.step("Копировать ресурс")
    def copy_resource(self, from_path: str, to_path: str) -> requests.Response:
        """POST /v1/disk/resources/copy"""
        return self._send_request(
            method="POST",
            endpoint=f"{YandexDiskEndpoints.RESOURCES}/copy",
            params={"from": from_path, "path": to_path, "overwrite": "false"}
        )

    @allure.step("Получить ссылку на скачивание файла")
    def get_download_link(self, disk_path: str) -> requests.Response:
        """GET /v1/disk/resources/download"""
        return self._send_request(
            method="GET",
            endpoint=f"{YandexDiskEndpoints.RESOURCES}/download",
            params={"path": disk_path}
        )

    @allure.step("Скачать контент файла")
    def download_file(self, download_url: str) -> requests.Response:
        """GET запрос на внешний URL для скачивания контента"""
        return requests.get(download_url)

    @allure.step("Получить метаданные ресурса")
    def get_resource_meta(self, disk_path: str) -> requests.Response:
        """GET /v1/disk/resources"""
        return self._send_request(
            method="GET",
            endpoint=YandexDiskEndpoints.RESOURCES,
            params={"path": disk_path}
        )

    @allure.step("Получить информацию о диске")
    def get_disk_info(self) -> requests.Response:
        return self._send_request("GET", YandexDiskEndpoints.DISK_ROOT)

    @allure.step("Создать папку")
    def create_folder(self, path: str) -> requests.Response:
        """PUT /v1/disk/resources?path={path}"""
        return self._send_request("PUT", YandexDiskEndpoints.RESOURCES, params={"path": path})

    @allure.step("Удалить папку")
    def delete_folder(self, path: str) -> requests.Response:
        """DELETE /v1/disk/resources?path={path}"""
        return self._send_request("DELETE", YandexDiskEndpoints.RESOURCES, params={"path": path})

    @allure.step("Восстановить папку из корзины")
    def restore_folder(self, path: str) -> requests.Response:
        """PUT /v1/disk/trash/resources/restore?path={path}"""
        return self._send_request("PUT", YandexDiskEndpoints.RESTORE, params={"path": path})

    @allure.step("Получить содержимое корзины")
    def get_trash_contents(self) -> requests.Response:
        """GET /v1/disk/trash/resources"""
        return self._send_request("GET", "/v1/disk/trash/resources")