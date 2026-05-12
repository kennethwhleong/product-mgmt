from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.product import SprintCreate, SprintOut, SprintUpdate
from app.services import product_service

router = APIRouter(prefix="/api/sprints", tags=["sprints"])


@router.get("", response_model=list[SprintOut])
def list_sprints(db: Session = Depends(get_db)):
    return product_service.list_sprints(db)


@router.get("/active", response_model=SprintOut | None)
def get_active_sprint(db: Session = Depends(get_db)):
    return product_service.get_active_sprint(db)


@router.get("/{sprint_id}", response_model=SprintOut)
def get_sprint(sprint_id: int, db: Session = Depends(get_db)):
    sprint = product_service.get_sprint(db, sprint_id)
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")
    return sprint


@router.post("", response_model=SprintOut, status_code=201)
def create_sprint(data: SprintCreate, db: Session = Depends(get_db)):
    return product_service.create_sprint(db, data)


@router.put("/{sprint_id}", response_model=SprintOut)
def update_sprint(sprint_id: int, data: SprintUpdate, db: Session = Depends(get_db)):
    sprint = product_service.get_sprint(db, sprint_id)
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")
    return product_service.update_sprint(db, sprint, data)


@router.delete("/{sprint_id}", status_code=204)
def delete_sprint(sprint_id: int, db: Session = Depends(get_db)):
    sprint = product_service.get_sprint(db, sprint_id)
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")
    product_service.delete_sprint(db, sprint)
