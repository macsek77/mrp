from __future__ import annotations

from collections import defaultdict
from datetime import date
from math import ceil

from .data_models import RoutingOperation, ScheduledOperation, SalesOrder, WorkCenter
from .objective import balanced_score

try:
    from ortools.sat.python import cp_model
except Exception:  # pragma: no cover - optional dependency at runtime
    cp_model = None


def _day_index(d: date, base: date) -> int:
    return (d - base).days


def schedule_orders(
    sales_orders: list[SalesOrder],
    routing: list[RoutingOperation],
    work_centers: list[WorkCenter],
    planning_start: date | None = None,
    engine: str = "heuristic",
) -> list[ScheduledOperation]:
    if engine == "cp_sat":
        return schedule_orders_cp_sat(
            sales_orders=sales_orders,
            routing=routing,
            work_centers=work_centers,
            planning_start=planning_start,
        )
    if engine != "heuristic":
        raise ValueError("engine must be either 'heuristic' or 'cp_sat'")

    if not sales_orders:
        return []
    if planning_start is None:
        planning_start = min(order.due_date for order in sales_orders)

    routing_by_item: dict[str, list[RoutingOperation]] = defaultdict(list)
    for op in routing:
        routing_by_item[op.item_id].append(op)
    for ops in routing_by_item.values():
        ops.sort(key=lambda x: x.sequence)

    wc_index = {wc.work_center_id: wc for wc in work_centers}
    wc_machine_cursor: dict[str, int] = defaultdict(int)
    scheduled: list[ScheduledOperation] = []

    sorted_orders = sorted(sales_orders, key=lambda x: (x.due_date, -x.priority))
    for order in sorted_orders:
        order_ready_day = 0
        for op in routing_by_item.get(order.item_id, []):
            wc = wc_index[op.work_center_id]
            machine_hours = op.setup_hours + op.run_hours_per_unit * order.quantity
            labor_hours = op.labor_hours_per_unit * order.quantity

            machine_days = ceil(machine_hours / max(1e-6, wc.machine_hours_per_day))
            labor_days = ceil(labor_hours / max(1e-6, wc.labor_hours_per_day))
            op_days = max(1, machine_days, labor_days)

            start_day = max(order_ready_day, wc_machine_cursor[op.work_center_id])
            end_day = start_day + op_days
            wc_machine_cursor[op.work_center_id] = end_day
            order_ready_day = end_day

            due_day = _day_index(order.due_date, planning_start)
            tardiness_days = max(0, end_day - due_day)
            utilization = min(1.0, machine_hours / max(1e-6, op_days * wc.machine_hours_per_day))
            estimated_cost = (
                machine_hours * wc.machine_hour_cost + labor_hours * wc.labor_hour_cost
            )
            score = balanced_score(tardiness_days, estimated_cost, utilization)

            scheduled.append(
                ScheduledOperation(
                    order_id=order.order_id,
                    item_id=order.item_id,
                    operation_id=op.operation_id,
                    work_center_id=op.work_center_id,
                    machine_id=op.machine_id,
                    sequence=op.sequence,
                    quantity=order.quantity,
                    start_day=start_day,
                    end_day=end_day,
                    tardiness_days=tardiness_days,
                    machine_hours=machine_hours,
                    labor_hours=labor_hours,
                    estimated_cost=estimated_cost,
                    score=score,
                )
            )
    return scheduled


def schedule_orders_cp_sat(
    sales_orders: list[SalesOrder],
    routing: list[RoutingOperation],
    work_centers: list[WorkCenter],
    planning_start: date | None = None,
) -> list[ScheduledOperation]:
    if cp_model is None:
        raise RuntimeError(
            "OR-Tools is not available. Install the 'ortools' package to use cp_sat scheduling."
        )
    if not sales_orders:
        return []
    if planning_start is None:
        planning_start = min(order.due_date for order in sales_orders)

    routing_by_item: dict[str, list[RoutingOperation]] = defaultdict(list)
    for op in routing:
        routing_by_item[op.item_id].append(op)
    for ops in routing_by_item.values():
        ops.sort(key=lambda x: x.sequence)

    wc_index = {wc.work_center_id: wc for wc in work_centers}
    tasks: list[dict] = []
    horizon = 0
    for order in sales_orders:
        for op in routing_by_item.get(order.item_id, []):
            wc = wc_index[op.work_center_id]
            machine_hours = op.setup_hours + op.run_hours_per_unit * order.quantity
            labor_hours = op.labor_hours_per_unit * order.quantity
            machine_days = ceil(machine_hours / max(1e-6, wc.machine_hours_per_day))
            labor_days = ceil(labor_hours / max(1e-6, wc.labor_hours_per_day))
            duration = max(1, machine_days, labor_days)
            horizon += duration
            tasks.append(
                {
                    "order_id": order.order_id,
                    "item_id": order.item_id,
                    "operation_id": op.operation_id,
                    "work_center_id": op.work_center_id,
                    "machine_id": op.machine_id,
                    "sequence": op.sequence,
                    "quantity": order.quantity,
                    "due_day": _day_index(order.due_date, planning_start),
                    "priority": order.priority,
                    "duration": duration,
                    "machine_hours": machine_hours,
                    "labor_hours": labor_hours,
                    "machine_day_capacity": wc.machine_hours_per_day,
                    "machine_hour_cost": wc.machine_hour_cost,
                    "labor_hour_cost": wc.labor_hour_cost,
                }
            )

    if not tasks:
        return []

    model = cp_model.CpModel()
    interval_by_task_idx: dict[int, tuple[cp_model.IntVar, cp_model.IntVar, cp_model.IntervalVar]] = {}
    order_to_indices: dict[str, list[int]] = defaultdict(list)
    wc_to_intervals: dict[str, list[cp_model.IntervalVar]] = defaultdict(list)

    for idx, task in enumerate(tasks):
        start = model.new_int_var(0, horizon, f"start_{idx}")
        end = model.new_int_var(0, horizon, f"end_{idx}")
        interval = model.new_interval_var(start, task["duration"], end, f"interval_{idx}")
        interval_by_task_idx[idx] = (start, end, interval)
        order_to_indices[task["order_id"]].append(idx)
        wc_to_intervals[task["work_center_id"]].append(interval)

    for wc_intervals in wc_to_intervals.values():
        model.add_no_overlap(wc_intervals)

    for indices in order_to_indices.values():
        sorted_indices = sorted(indices, key=lambda i: tasks[i]["sequence"])
        for i in range(1, len(sorted_indices)):
            prev_end = interval_by_task_idx[sorted_indices[i - 1]][1]
            cur_start = interval_by_task_idx[sorted_indices[i]][0]
            model.add(cur_start >= prev_end)

    order_end_vars: dict[str, cp_model.IntVar] = {}
    tardiness_vars: list[cp_model.IntVar] = []
    for order_id, indices in order_to_indices.items():
        sorted_indices = sorted(indices, key=lambda i: tasks[i]["sequence"])
        last_end = interval_by_task_idx[sorted_indices[-1]][1]
        order_end_vars[order_id] = last_end
        due_day = tasks[sorted_indices[-1]]["due_day"]
        tardiness = model.new_int_var(0, horizon, f"tardy_{order_id}")
        model.add(tardiness >= last_end - due_day)
        tardiness_vars.append(tardiness)

    makespan = model.new_int_var(0, horizon, "makespan")
    model.add_max_equality(makespan, list(order_end_vars.values()))
    model.minimize(sum(tardiness_vars) * 20 + makespan)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10.0
    status = solver.solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError("CP-SAT could not find a feasible schedule.")

    scheduled: list[ScheduledOperation] = []
    for idx, task in enumerate(tasks):
        start_var, end_var, _ = interval_by_task_idx[idx]
        start_day = solver.value(start_var)
        end_day = solver.value(end_var)
        tardiness_days = max(0, end_day - task["due_day"])
        utilization = min(
            1.0, task["machine_hours"] / max(1e-6, task["duration"] * task["machine_day_capacity"])
        )
        estimated_cost = (
            task["machine_hours"] * task["machine_hour_cost"]
            + task["labor_hours"] * task["labor_hour_cost"]
        )
        score = balanced_score(tardiness_days, estimated_cost, utilization)
        scheduled.append(
            ScheduledOperation(
                order_id=task["order_id"],
                item_id=task["item_id"],
                operation_id=task["operation_id"],
                work_center_id=task["work_center_id"],
                    machine_id=task["machine_id"],
                sequence=task["sequence"],
                quantity=task["quantity"],
                start_day=start_day,
                end_day=end_day,
                tardiness_days=tardiness_days,
                machine_hours=task["machine_hours"],
                labor_hours=task["labor_hours"],
                estimated_cost=estimated_cost,
                score=score,
            )
        )
    return sorted(scheduled, key=lambda x: (x.order_id, x.sequence))
