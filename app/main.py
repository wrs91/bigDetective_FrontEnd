from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import (
    ContractsResponse,
    PackagingPreviewRequest,
    PackagingResponse,
    ProductListResponse,
    RetailProduct,
    RetailProductCreate,
    RetailProductUpdate,
)
from app.packaging_service import build_packaging_result
from app.repository import RetailRepository


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="New Retail Core Modules",
    description="Focused MVP for product management and packaging model.",
    version="0.3.0",
)
app.state.repository = RetailRepository()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def get_repository(request: Request) -> RetailRepository:
    return request.app.state.repository


@app.get("/")
def read_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/contracts", response_model=ContractsResponse)
def get_contracts(request: Request) -> ContractsResponse:
    return get_repository(request).get_contracts()


@app.get("/api/products", response_model=ProductListResponse)
def list_products(request: Request) -> ProductListResponse:
    products = get_repository(request).list_products()
    return ProductListResponse(total=len(products), items=products)


@app.get("/api/products/{product_id}", response_model=RetailProduct)
def get_product(product_id: str, request: Request) -> RetailProduct:
    product = get_repository(request).get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/api/products", response_model=RetailProduct, status_code=201)
def create_product(payload: RetailProductCreate, request: Request) -> RetailProduct:
    return get_repository(request).create_product(payload)


@app.put("/api/products/{product_id}", response_model=RetailProduct)
def update_product(
    product_id: str, payload: RetailProductUpdate, request: Request
) -> RetailProduct:
    product = get_repository(request).update_product(product_id, payload)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.delete("/api/products/{product_id}", status_code=204)
def delete_product(product_id: str, request: Request) -> None:
    deleted = get_repository(request).delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")


@app.post("/api/packaging/preview", response_model=PackagingResponse)
def preview_packaging(payload: PackagingPreviewRequest, request: Request) -> PackagingResponse:
    products = get_repository(request).list_products()
    return build_packaging_result(payload, products)
