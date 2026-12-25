from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Metro, RentHistory
from app.schemas import MetroPage, RentTrend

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


@app.get("/v1/metros/{cbsa_code}/rent-trend", response_model=RentTrend)
def rent_trend(
    cbsa_code: str,
    session: Annotated[Session, Depends(get_session)],
    start: date = date(2015, 1, 1),
    end: date | None = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 200,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    metro = session.get(Metro, cbsa_code)
    if metro is None:
        raise HTTPException(status_code=404, detail=f"No metro with code {cbsa_code}")
    if end and end < start:
        raise HTTPException(status_code=422, detail="end must be on or after start")

    query = select(RentHistory).where(
        RentHistory.cbsa_code == cbsa_code, RentHistory.month >= start
    )
    if end:
        query = query.where(RentHistory.month <= end)

    total = session.scalar(select(func.count()).select_from(query.subquery()))
    months = session.scalars(
        query.order_by(RentHistory.month).limit(limit).offset(offset)
    ).all()

    return {
        "metro": metro,
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": months,
    }