from typing import Any, TypeVar

from fastapi import HTTPException
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.domain.models import Base

Model = TypeVar("Model", bound=Base)


def paginate(db: Session, statement: Select, page: int, size: int) -> dict[str, Any]:
    page = max(page, 1)
    size = min(max(size, 1), 100)
    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    items = db.scalars(statement.offset((page - 1) * size).limit(size)).all()
    return {"items": items, "total": total, "page": page, "size": size}


def get_or_404(db: Session, model: type[Model], object_id: int) -> Model:
    item = db.get(model, object_id)
    if not item:
        raise HTTPException(status_code=404, detail="Registro nao encontrado")
    return item


def apply_updates(item: Model, data: dict[str, Any]) -> Model:
    for key, value in data.items():
        setattr(item, key, value)
    return item
