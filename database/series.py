from .database import _insert, _get_one, _get_all, _update, _delete, _verify_columns

ALLOWED_COLUMNS = {"name"}


def add_series(name:str) -> int:
    return _insert(
        "Series",
        "name",
        (name,)
    )


def get_series(series_id:int) -> dict | None:
    return _get_one("Series", series_id)


def get_all_series() -> list[dict]:
    return _get_all("Series")


def update_series(series_id:int, data:dict) -> bool:
    _verify_columns(ALLOWED_COLUMNS, data)
    return _update("Series", series_id, data)


def delete_series(series_id:int) -> bool:
    return _delete("Series", series_id)