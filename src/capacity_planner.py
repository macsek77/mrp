from __future__ import annotations

from collections import defaultdict

from .data_models import OperationLoad, RoutingOperation, SalesOrder


def build_operation_loads(
    sales_orders: list[SalesOrder],
    routing: list[RoutingOperation],
) -> list[OperationLoad]:
    routing_by_item: dict[str, list[RoutingOperation]] = defaultdict(list)
    for op in routing:
        routing_by_item[op.item_id].append(op)
    for ops in routing_by_item.values():
        ops.sort(key=lambda o: o.sequence)

    loads: list[OperationLoad] = []
    for so in sales_orders:
        for op in routing_by_item.get(so.item_id, []):
            machine_hours = op.setup_hours + (op.run_hours_per_unit * so.quantity)
            labor_hours = op.labor_hours_per_unit * so.quantity
            loads.append(
                OperationLoad(
                    order_id=so.order_id,
                    item_id=so.item_id,
                    operation_id=op.operation_id,
                    work_center_id=op.work_center_id,
                    machine_id=op.machine_id,
                    quantity=so.quantity,
                    machine_hours=machine_hours,
                    labor_hours=labor_hours,
                    due_date=so.due_date,
                    priority=so.priority,
                )
            )
    return loads


def aggregate_capacity_by_work_center(loads: list[OperationLoad]) -> dict[str, dict[str, float]]:
    agg: dict[str, dict[str, float]] = defaultdict(lambda: {"machine_hours": 0.0, "labor_hours": 0.0})
    for load in loads:
        agg[load.work_center_id]["machine_hours"] += load.machine_hours
        agg[load.work_center_id]["labor_hours"] += load.labor_hours
    return dict(agg)
