import csv

from app.database import Base, SessionLocal, engine
from app.models import Metro


def load_metros(session):
    with open("data/metro_crosswalk.csv", newline="") as file:
        rows = list(csv.DictReader(file))

    for row in rows:
        metro = Metro(
            cbsa_code=row["cbsa_code"],
            name=row["metro"],
            state=row["metro"].split(", ")[-1],
            cbsa_title=row["cbsa_title"],
        )
        session.merge(metro)

    return len(rows)


if __name__ == "__main__":
    Base.metadata.create_all(engine)

    with SessionLocal() as session:
        count = load_metros(session)
        session.commit()

    print(f"Loaded {count} metros")