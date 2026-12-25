import csv
from datetime import date

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.database import Base, SessionLocal, engine
from app.models import Metro, RentHistory

NUMBER_COLUMNS = ["rent", "rent_yoy_pct", "jobs_yoy_pct", "permits_per_1000_jobs"]


def read_csv(path):
    with open(path, newline="") as file:
        return list(csv.DictReader(file))


def to_number(text):
    return float(text) if text else None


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
    codes = {metro.name: metro.cbsa_code for metro in session.scalars(select(Metro))}
    records = []

    for row in read_csv("data/history.csv"):
        if row["metro"] == "United States":
            continue

        record = {
            "cbsa_code": codes[row["metro"]],
            "month": date.fromisoformat(row["month"] + "-01"),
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


if __name__ == "__main__":
    Base.metadata.create_all(engine)

    with SessionLocal() as session:
        metro_count = load_metros(session)
        history_count = load_rent_history(session)
        session.commit()

    print(f"Loaded {metro_count} metros")
    print(f"Loaded {history_count} months of rent history")