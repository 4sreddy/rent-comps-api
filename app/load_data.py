import csv
import json
from datetime import date

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.database import Base, SessionLocal, engine
from app.models import Forecast, Metro, RentHistory

NUMBER_COLUMNS = ["rent", "rent_yoy_pct", "jobs_yoy_pct", "permits_per_1000_jobs"]


def read_csv(path):
    with open(path, newline="") as file:
        return list(csv.DictReader(file))


def to_number(text):
    return float(text) if text else None


def to_month(text):
    return date.fromisoformat(text + "-01")


def get_codes(session):
    return {metro.name: metro.cbsa_code for metro in session.scalars(select(Metro))}


def load_metros(session):
    rows = read_csv("data/metro_crosswalk.csv")

    for row in rows:
        metro = Metro(
            cbsa_code=row["cbsa_code"],
            name=row["metro"],
            state=row["metro"].split(", ")[-1],
            cbsa_title=row["cbsa_title"],
        )
        session.merge(metro)

    return len(rows)


def load_rent_history(session):
    codes = get_codes(session)
    records = []

    for row in read_csv("data/history.csv"):
        if row["metro"] == "United States":
            continue

        record = {
            "cbsa_code": codes[row["metro"]],
            "month": to_month(row["month"]),
        }
        for column in NUMBER_COLUMNS:
            record[column] = to_number(row[column])
        records.append(record)

    statement = insert(RentHistory)
    statement = statement.on_conflict_do_update(
        index_elements=["cbsa_code", "month"],
        set_={column: statement.excluded[column] for column in NUMBER_COLUMNS},
    )
    session.execute(statement, records)

    return len(records)


def load_forecasts(session):
    codes = get_codes(session)
    rows = read_csv("data/forecasts.csv")

    with open("data/info.json") as file:
        info = json.load(file)

    for row in rows:
        forecast = Forecast(
            cbsa_code=codes[row["metro"]],
            as_of=to_month(info["as_of"]),
            forecast_for=to_month(info["forecast_for"]),
            naive_forecast_pct=float(row["naive_forecast_pct"]),
            naive_label=row["label"].lower(),
            boosting_forecast_pct=float(row["boosting_forecast_pct"]),
            boosting_label=row["boosting_label"].lower(),
        )
        session.merge(forecast)

    return len(rows)


if __name__ == "__main__":
    Base.metadata.create_all(engine)

    with SessionLocal() as session:
        metro_count = load_metros(session)
        history_count = load_rent_history(session)
        forecast_count = load_forecasts(session)
        session.commit()

    print(f"Loaded {metro_count} metros")
    print(f"Loaded {history_count} months of rent history")
    print(f"Loaded {forecast_count} forecasts")