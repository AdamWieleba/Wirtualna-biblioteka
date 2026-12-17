import database.series as db

def list_series() -> list[dict]:
    return db.get_all_series()


def get_series(series_id: int) -> dict | None:
    return db.get_series(series_id)


def list_books_by_series(series_id: int) -> list[dict]:
    return db.get_books_by_series(series_id)


def create_series(data: dict) -> dict:
    series_id = db.add_series(**data)

    series = db.get_series(series_id)

    if series is None:
        raise RuntimeError(
            f"Series {series_id} was not found after insertion"
        )

    return series


def edit_series(series_id: int, data: dict) -> dict | None:
    if not db.update_series(series_id, data):
        return None

    return db.get_series(series_id)


def remove_series(series_id: int) -> bool:
    return db.delete_series(series_id)

