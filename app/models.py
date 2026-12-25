from datetime import date

from sqlalchemy import ForeignKey, String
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