from datetime import datetime

from pydantic import BaseModel


# --- Sprint schemas ---

class SprintBase(BaseModel):
    name: str
    goal: str | None = None
    status: str = "planning"
    start_date: datetime | None = None
    end_date: datetime | None = None


class SprintCreate(SprintBase):
    pass


class SprintUpdate(SprintBase):
    pass


class SprintOut(SprintBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Product schemas ---

class ProductBase(BaseModel):
    name: str
    description: str | None = None
    status: str = "backlog"
    priority: str = "medium"
    owner: str | None = None
    story_type: str = "feature"
    story_points: int | None = None
    sprint_id: int | None = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ProductBase):
    pass


class ProductOut(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
