from contextlib import asynccontextmanager
from ipaddress import ip_address, ip_network

from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.api.products import router as products_router
from app.api.sprints import router as sprints_router
from app.config import settings
from app.database import Base, engine, get_db
from app.services import product_service

_ALLOWED_NETS = [ip_network(n) for n in settings.allowed_networks.split(",")]


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Agile Product Management", lifespan=lifespan)
templates = Jinja2Templates(directory="app/templates")


@app.middleware("http")
async def restrict_to_internal_networks(request: Request, call_next):
    client_ip = request.client.host if request.client else "0.0.0.0"
    addr = ip_address(client_ip)
    if not any(addr in net for net in _ALLOWED_NETS):
        return JSONResponse(status_code=403, content={"detail": "Access denied"})
    return await call_next(request)

app.include_router(products_router)
app.include_router(sprints_router)


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/products/new", response_class=HTMLResponse)
def new_product(request: Request):
    return templates.TemplateResponse("form.html", {"request": request, "product": None})


@app.get("/products/{product_id}/edit", response_class=HTMLResponse)
def edit_product(request: Request, product_id: int, db: Session = Depends(get_db)):
    product = product_service.get_product(db, product_id)
    return templates.TemplateResponse("form.html", {"request": request, "product": product})
