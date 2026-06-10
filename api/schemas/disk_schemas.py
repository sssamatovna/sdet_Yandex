from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

# =====================================================================
# JSON SCHEMA ДЛЯ ТС-05 (Задание D7)
# Вынесена в самый верх, чтобы Pydantic не путал её с полями моделей!
# =====================================================================
RESOURCES_FOLDER_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "FolderInfoResponse",
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "path": {"type": "string"},
        "type": {"type": "string", "enum": ["dir"]},
        "_embedded": {
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "path": {"type": "string"},
                            "type": {"type": "string"},
                            "mime_type": {"type": "string"}
                        },
                        "required": ["name", "path", "type"]
                    }
                },
                "limit": {"type": "integer"},
                "offset": {"type": "integer"}
            },
            "required": ["items", "limit", "offset"]
        }
    },
    "required": ["name", "path", "type"]
}


# =====================================================================
# СХЕМЫ ДЛЯ ТС-03 И ТС-04 (Новые автотесты)
# =====================================================================

class ResourceCopySuccess(BaseModel):
    name: str
    mime_type: str = Field(alias="mime_type")
    media_type: str = Field(alias="media_type")

    model_config = ConfigDict(populate_by_name=True)


class ResourceErrorResponse(BaseModel):
    error: str
    message: str
    description: str


class ResourceDownloadLink(BaseModel):
    href: str
    method: str


# =====================================================================
# СХЕМЫ ИЗ ПРЕДЫДУЩИХ ЗАДАНИЙ (Для сохранения обратной совместимости)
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