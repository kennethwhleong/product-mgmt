from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.api.products import router as products_router
from app.database import Base, engine, get_db
from app.services import product_service


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Product Management", lifespan=lifespan)
templates = Jinja2Templates(directory="app/templates")

app.include_router(products_router)


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, status: str = None, db: Session = Depends(get_db)):
    products = product_service.list_products(db, status=status)
    return templates.TemplateResponse("index.html", {"request": request, "products": products, "status": status})


@app.get("/products/new", response_class=HTMLResponse)
def new_product(request: Request):
    return templates.TemplateResponse("form.html", {"request": request, "product": None})


@app.get("/products/{product_id}/edit", response_class=HTMLResponse)
def edit_product(request: Request, product_id: int, db: Session = Depends(get_db)):
    product = product_service.get_product(db, product_id)
    return templates.TemplateResponse("form.html", {"request": request, "product": product})
