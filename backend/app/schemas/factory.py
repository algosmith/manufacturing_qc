from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.production_line import MaterialType


class FactoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    location: str | None = Field(default=None, max_length=255)
    timezone: str = Field(default="UTC", min_length=1, max_length=64)


class FactoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    location: str | None = Field(default=None, max_length=255)
    timezone: str | None = Field(default=None, min_length=1, max_length=64)


class FactoryRead(BaseModel):
    id: str
    name: str
    location: str | None
    timezone: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductionLineCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    material_type: MaterialType = MaterialType.textile


class ProductionLineUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    material_type: MaterialType | None = None


class ProductionLineRead(BaseModel):
    id: str
    factory_id: str
    name: str
    material_type: MaterialType
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
