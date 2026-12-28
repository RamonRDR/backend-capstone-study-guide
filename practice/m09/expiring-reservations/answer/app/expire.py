"""Write in the table which reservations expired. Run it once a day, or never: python -m app.expire"""
from app.database import build_engine
from app.settings import load_settings
from app.stock import expire_reservations


def main() -> None:
    engine = build_engine(load_settings().database_url)
    count = expire_reservations(engine)
    engine.dispose()
    print(f"{count} reservations expired.")


if __name__ == "__main__":
    main()
