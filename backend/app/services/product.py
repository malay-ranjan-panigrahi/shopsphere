from sqlalchemy.orm import Session

from app.repositories.product import (
    create_product,
    get_product_by_id,
    get_all_products,
    update_product,
    delete_product
)

from app.schemas.product import ProductCreate, ProductUpdate


def add_product(db: Session, product_data: ProductCreate):
    return create_product(db, product_data)


def list_products(
    db: Session,
    skip: int = 0,
    limit: int = 20
):
    return get_all_products(db, skip, limit)


def retrieve_product(db: Session, product_id: int):
    product = get_product_by_id(db, product_id)

    if not product or not product.is_active:
        raise ValueError("Product not found")

    return product


def modify_product(
    db: Session,
    product_id: int,
    product_data: ProductUpdate
):
    product = retrieve_product(db, product_id)

    return update_product(db, product, product_data)


def remove_product(db: Session, product_id: int):
    product = retrieve_product(db, product_id)

    delete_product(db, product)

    return {"message": "Product deleted successfully"}