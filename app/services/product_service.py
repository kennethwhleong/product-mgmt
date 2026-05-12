from sqlalchemy.orm import Session

from app.models.product import Product, Sprint
from app.schemas.product import ProductCreate, ProductUpdate, SprintCreate, SprintUpdate


# --- Product operations ---

def list_products(db: Session, status: str | None = None, sprint_id: int | None = None) -> list[Product]:
    query = db.query(Product)
    if status:
        query = query.filter(Product.status == status)
    if sprint_id is not None:
        query = query.filter(Product.sprint_id == sprint_id)
    return query.order_by(Product.updated_at.desc()).all()


def get_product(db: Session, product_id: int) -> Product | None:
    return db.query(Product).filter(Product.id == product_id).first()


def create_product(db: Session, data: ProductCreate) -> Product:
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product: Product, data: ProductUpdate) -> Product:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product: Product) -> None:
    db.delete(product)
    db.commit()


def get_stats(db: Session, sprint_id: int | None = None) -> dict:
    query = db.query(Product)
    if sprint_id is not None:
        query = query.filter(Product.sprint_id == sprint_id)
    products = query.all()
    total = len(products)
    by_status = {}
    by_priority = {}
    total_points = 0
    done_points = 0
    for p in products:
        by_status[p.status] = by_status.get(p.status, 0) + 1
        by_priority[p.priority] = by_priority.get(p.priority, 0) + 1
        if p.story_points:
            total_points += p.story_points
            if p.status == "done":
                done_points += p.story_points
    owners = len({p.owner for p in products if p.owner})
    return {
        "total": total,
        "by_status": by_status,
        "by_priority": by_priority,
        "owners": owners,
        "total_points": total_points,
        "done_points": done_points,
    }


# --- Sprint operations ---

def list_sprints(db: Session) -> list[Sprint]:
    return db.query(Sprint).order_by(Sprint.created_at.desc()).all()


def get_sprint(db: Session, sprint_id: int) -> Sprint | None:
    return db.query(Sprint).filter(Sprint.id == sprint_id).first()


def get_active_sprint(db: Session) -> Sprint | None:
    return db.query(Sprint).filter(Sprint.status == "active").first()


def create_sprint(db: Session, data: SprintCreate) -> Sprint:
    sprint = Sprint(**data.model_dump())
    db.add(sprint)
    db.commit()
    db.refresh(sprint)
    return sprint


def update_sprint(db: Session, sprint: Sprint, data: SprintUpdate) -> Sprint:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(sprint, key, value)
    db.commit()
    db.refresh(sprint)
    return sprint


def delete_sprint(db: Session, sprint: Sprint) -> None:
    db.delete(sprint)
    db.commit()


def get_velocity(db: Session, num_sprints: int = 5) -> list[dict]:
    completed = db.query(Sprint).filter(Sprint.status == "completed").order_by(Sprint.end_date.desc()).limit(num_sprints).all()
    result = []
    for s in reversed(completed):
        points = sum(p.story_points or 0 for p in s.stories if p.status == "done")
        result.append({"sprint_id": s.id, "name": s.name, "completed_points": points})
    return result
