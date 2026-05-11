from datetime import datetime

from pydantic import BaseModel


class ProductBase(BaseModel):
    name: str
    description: str | None = None
    status: str = "backlog"
    priority: str = "medium"
    owner: str | None = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ProductBase):
    pass


class ProductOut(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
