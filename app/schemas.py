from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class MetroOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    cbsa_code: str
    name: str
    state: str


class MetroPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[MetroOut]


class RentMonth(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    month: date
    rent: float | None
    rent_yoy_pct: float | None


class RentTrend(BaseModel):
    metro: MetroOut
    total: int
    limit: int
    offset: int
    items: list[RentMonth]


class ForecastModel(StrEnum):
    naive = "naive"
    boosting = "boosting"


class Label(StrEnum):
    overweight = "overweight"
    neutral = "neutral"
    underweight = "underweight"


class ForecastOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    metro: MetroOut
    as_of: date
    forecast_for: date
    naive_forecast_pct: float
    naive_label: Label
    boosting_forecast_pct: float
    boosting_label: Label


class RankedMetro(BaseModel):
    rank: int
    metro: MetroOut
    forecast_pct: float
    label: Label


class RankingPage(BaseModel):
    model: ForecastModel
    as_of: date
    forecast_for: date
    total: int
    limit: int
    offset: int
    items: list[RankedMetro]


class ComparedMetro(BaseModel):
    metro: MetroOut
    rent: float | None
    rent_yoy_pct: float | None
    rent_change_5y_pct: float | None
    jobs_yoy_pct: float | None
    naive_forecast_pct: float
    boosting_forecast_pct: float


class Comparison(BaseModel):
    as_of: date
    forecast_for: date
    items: list[ComparedMetro]