import sys

from app.auth import create_api_key
from app.database import Base, SessionLocal, engine

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: uv run python -m app.create_key NAME")

    Base.metadata.create_all(engine)

    with SessionLocal() as session:
        key = create_api_key(session, sys.argv[1])

    print(f"API key for {sys.argv[1]}: {key}")
    print("Save it now. It can't be shown again.")