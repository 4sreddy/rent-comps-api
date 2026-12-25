from typing import Annotated

from fastapi import Depends, FastAPI, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Metro
from app.schemas import MetroPage

app = FastAPI(
    title="Rent Comps API",
    description="Metro-level rent trends and forecasts for the 50 largest US metros.",
    version="0.1.0",
)


def get_session():
    with SessionLocal() as session:
        yield session


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/v1/metros", response_model=MetroPage)
def list_metros(
    session: Annotated[Session, Depends(get_session)],
    state: Annotated[str | None, Query(min_length=2, max_length=2)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    query = select(Metro)
    if state:
        query = query.where(Metro.state == state.upper())

    total = session.scalar(select(func.count()).select_from(query.subquery()))
    metros = session.scalars(
        query.order_by(Metro.name).limit(limit).offset(offset)
    ).all()

    return {"total": total, "limit": limit, "offset": offset, "items": metros}