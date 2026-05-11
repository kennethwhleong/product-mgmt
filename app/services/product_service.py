from sqlalchemy.orm import Session

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


def list_products(db: Session, status: str | None = None) -> list[Product]:
    query = db.query(Product)
    if status:
        query = query.filter(Product.status == status)
    return query.order_by(Product.updated_at.desc()).all()


def get_stats(db: Session) -> dict:
    products = db.query(Product).all()
    total = len(products)
    by_status = {}
    by_priority = {}
    for p in products:
        by_status[p.status] = by_status.get(p.status, 0) + 1
        by_priority[p.priority] = by_priority.get(p.priority, 0) + 1
    owners = len({p.owner for p in products if p.owner})
    return {"total": total, "by_status": by_status, "by_priority": by_priority, "owners": owners}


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
