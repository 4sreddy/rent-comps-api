from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Forecast, Metro, RentHistory
from app.schemas import (
    ForecastModel,
    ForecastOut,
    Label,
    MetroPage,
    RankingPage,
    RentTrend,
)

app = FastAPI(
    title="Rent Comps API",
    description="Metro-level rent trends and forecasts for the 50 largest US metros.",
    version="0.1.0",
)


def get_session():
    with SessionLocal() as session:
        yield session


def get_metro_or_404(session, cbsa_code):
    metro = session.get(Metro, cbsa_code)
    if metro is None:
        raise HTTPException(status_code=404, detail=f"No metro with code {cbsa_code}")
    return metro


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
    metro = get_metro_or_404(session, cbsa_code)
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


@app.get("/v1/metros/{cbsa_code}/forecast", response_model=ForecastOut)
def forecast(
    cbsa_code: str,
    session: Annotated[Session, Depends(get_session)],
):
    """Naive carries current rent growth forward. Boosting is a machine learning model."""
    get_metro_or_404(session, cbsa_code)

    latest = session.scalar(
        select(Forecast)
        .where(Forecast.cbsa_code == cbsa_code)
        .order_by(Forecast.as_of.desc())
        .limit(1)
    )
    if latest is None:
        raise HTTPException(status_code=404, detail=f"No forecast for {cbsa_code}")

    return latest


@app.get("/v1/rankings", response_model=RankingPage)
def rankings(
    session: Annotated[Session, Depends(get_session)],
    model: ForecastModel = ForecastModel.naive,
    label: Label | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    """Metros ranked by forecast 12-month rent growth, highest first."""
    if model == ForecastModel.naive:
        pct, label_column = Forecast.naive_forecast_pct, Forecast.naive_label
    else:
        pct, label_column = Forecast.boosting_forecast_pct, Forecast.boosting_label

    latest_month = session.scalar(select(func.max(Forecast.as_of)))
    if latest_month is None:
        raise HTTPException(status_code=404, detail="No forecasts loaded")

    ranked = (
        select(
            Forecast.cbsa_code,
            Forecast.forecast_for,
            pct.label("forecast_pct"),
            label_column.label("label"),
            func.rank().over(order_by=pct.desc()).label("rank"),
        )
        .where(Forecast.as_of == latest_month)
        .subquery()
    )
    query = select(Metro, ranked).join(ranked, ranked.c.cbsa_code == Metro.cbsa_code)
    if label:
        query = query.where(ranked.c.label == label)

    forecast_for = session.scalar(select(func.max(ranked.c.forecast_for)))
    matches = query.with_only_columns(Metro.cbsa_code).subquery()
    total = session.scalar(select(func.count()).select_from(matches))
    rows = session.execute(
        query.order_by(ranked.c.rank, Metro.name).limit(limit).offset(offset)
    ).all()

    return {
        "model": model,
        "as_of": latest_month,
        "forecast_for": forecast_for,
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "rank": row.rank,
                "metro": row.Metro,
                "forecast_pct": row.forecast_pct,
                "label": row.label,
            }
            for row in rows
        ],
    }