from datetime import date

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