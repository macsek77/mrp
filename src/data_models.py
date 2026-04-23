from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class SalesOrder:
    order_id: str
    item_id: str
    quantity: float
    due_date: date
    priority: int = 1


@dataclass(frozen=True)
class PurchaseOrder:
    po_id: str
    item_id: str
    quantity: float
    due_date: date


@dataclass(frozen=True)
class InventoryItem:
    item_id: str
    on_hand: float
    safety_stock: float = 0.0


@dataclass(frozen=True)
class Item:
    item_id: str
    min_purchase_qty: float = 0.0
    procurement_lead_time_days: int = 0
    lot_size: float = 1.0
    unit_cost: float = 0.0


@dataclass(frozen=True)
class BOMItem:
    parent_item_id: str
    component_item_id: str
    quantity_per: float


@dataclass(frozen=True)
class RoutingOperation:
    item_id: str
    operation_id: str
    work_center_id: str
    machine_id: str
    sequence: int
    setup_hours: float
    run_hours_per_unit: float
    labor_hours_per_unit: float


@dataclass(frozen=True)
class WorkCenter:
    work_center_id: str
    machine_hours_per_day: float
    labor_hours_per_day: float
    machine_hour_cost: float = 0.0
    labor_hour_cost: float = 0.0


@dataclass
class NetRequirement:
    item_id: str
    gross_demand: float = 0.0
    available_supply: float = 0.0
    net_shortage: float = 0.0


@dataclass
class OperationLoad:
    order_id: str
    item_id: str
    operation_id: str
    work_center_id: str
    machine_id: str
    quantity: float
    machine_hours: float
    labor_hours: float
    due_date: date
    priority: int


@dataclass
class ScheduledOperation:
    order_id: str
    item_id: str
    operation_id: str
    work_center_id: str
    machine_id: str
    sequence: int
    quantity: float
    start_day: int
    end_day: int
    tardiness_days: int
    machine_hours: float
    labor_hours: float
    estimated_cost: float
    score: float
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class ProcurementRecommendation:
    item_id: str
    recommended_qty: float
    required_on_day: int
    order_release_day: int
    lead_time_days: int
    estimated_cost: float
    reason: str
    supplier: Optional[str] = None
