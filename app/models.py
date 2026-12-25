from datetime import date, datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Metro(Base):
    __tablename__ = "metros"

    cbsa_code: Mapped[str] = mapped_column(String(5), primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    state: Mapped[str] = mapped_column(String(2), index=True)
    cbsa_title: Mapped[str]


class RentHistory(Base):
    __tablename__ = "rent_history"

    cbsa_code: Mapped[str] = mapped_column(
        ForeignKey("metros.cbsa_code"), primary_key=True
    )
    month: Mapped[date] = mapped_column(primary_key=True)
    rent: Mapped[float | None]
    rent_yoy_pct: Mapped[float | None]
    jobs_yoy_pct: Mapped[float | None]
    permits_per_1000_jobs: Mapped[float | None]


class Forecast(Base):
    __tablename__ = "forecasts"

    cbsa_code: Mapped[str] = mapped_column(
        ForeignKey("metros.cbsa_code"), primary_key=True
    )
    as_of: Mapped[date] = mapped_column(primary_key=True)
    forecast_for: Mapped[date]
    naive_forecast_pct: Mapped[float]
    naive_label: Mapped[str]
    boosting_forecast_pct: Mapped[float]
    boosting_label: Mapped[str]

    metro: Mapped[Metro] = relationship()


class ApiKey(Base):
    __tablename__ = "api_keys"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    key_hash: Mapped[str] = mapped_column(String(64), unique=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )