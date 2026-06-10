from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

# ===============
# СХЕМЫ ДЛЯ D6
# ===============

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


# =============================
# СХЕМЫ ИЗ ПРЕДЫДУЩИХ ЗАДАНИЙ
# =============================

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