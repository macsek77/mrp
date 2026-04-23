from __future__ import annotations

from dataclasses import fields
from datetime import date
from pathlib import Path
from typing import Callable, Iterable, TypeVar

import pandas as pd

from .data_models import (
    Item,
    BOMItem,
    InventoryItem,
    PurchaseOrder,
    RoutingOperation,
    SalesOrder,
    WorkCenter,
)

T = TypeVar("T")


def _require_columns(df: pd.DataFrame, required: set[str], source_name: str) -> None:
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{source_name} missing required columns: {sorted(missing)}")


def _to_records(df: pd.DataFrame, model: type[T], source_name: str) -> list[T]:
    required = {f.name for f in fields(model)}
    _require_columns(df, required, source_name)
    return [model(**row) for row in df[list(required)].to_dict(orient="records")]


def _parse_dates(df: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    parsed = df.copy()
    for col in columns:
        if col in parsed:
            parsed[col] = pd.to_datetime(parsed[col]).dt.date
    return parsed


def _read(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    return pd.read_excel(path)


def load_sales_orders(path: str | Path) -> list[SalesOrder]:
    df = _parse_dates(_read(Path(path)), ["due_date"])
    return _to_records(df, SalesOrder, str(path))


def load_purchase_orders(path: str | Path) -> list[PurchaseOrder]:
    df = _parse_dates(_read(Path(path)), ["due_date"])
    return _to_records(df, PurchaseOrder, str(path))


def load_inventory(path: str | Path) -> list[InventoryItem]:
    df = _read(Path(path))
    return _to_records(df, InventoryItem, str(path))


def load_items(path: str | Path) -> list[Item]:
    df = _read(Path(path))
    return _to_records(df, Item, str(path))


def load_bom(path: str | Path) -> list[BOMItem]:
    df = _read(Path(path))
    return _to_records(df, BOMItem, str(path))


def load_routing(path: str | Path) -> list[RoutingOperation]:
    df = _read(Path(path))
    return _to_records(df, RoutingOperation, str(path))


def load_work_centers(path: str | Path) -> list[WorkCenter]:
    df = _read(Path(path))
    return _to_records(df, WorkCenter, str(path))
