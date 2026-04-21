from __future__ import annotations

from pathlib import Path

import pandas as pd

from .data_models import NetRequirement, ProcurementRecommendation, ScheduledOperation


def _write_csv(rows: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_path, index=False)


def export_production_plan(schedule: list[ScheduledOperation], output_dir: str | Path) -> Path:
    out = Path(output_dir) / "production_plan.csv"
    rows = [
        {
            "order_id": s.order_id,
            "item_id": s.item_id,
            "operation_id": s.operation_id,
            "work_center_id": s.work_center_id,
            "machine_id": s.machine_id,
            "start_day": s.start_day,
            "end_day": s.end_day,
            "quantity": s.quantity,
            "tardiness_days": s.tardiness_days,
        }
        for s in schedule
    ]
    _write_csv(rows, out)
    return out


def export_labor_plan(schedule: list[ScheduledOperation], output_dir: str | Path) -> Path:
    out = Path(output_dir) / "labor_plan.csv"
    rows = [
        {
            "work_center_id": s.work_center_id,
            "machine_id": s.machine_id,
            "order_id": s.order_id,
            "operation_id": s.operation_id,
            "labor_hours": s.labor_hours,
            "start_day": s.start_day,
            "end_day": s.end_day,
        }
        for s in schedule
    ]
    _write_csv(rows, out)
    return out


def export_capacity_load(schedule: list[ScheduledOperation], output_dir: str | Path) -> Path:
    out = Path(output_dir) / "capacity_load.csv"
    rows = [
        {
            "work_center_id": s.work_center_id,
            "machine_id": s.machine_id,
            "order_id": s.order_id,
            "operation_id": s.operation_id,
            "machine_hours": s.machine_hours,
            "labor_hours": s.labor_hours,
            "score": s.score,
        }
        for s in schedule
    ]
    _write_csv(rows, out)
    return out


def export_capacity_by_machine(schedule: list[ScheduledOperation], output_dir: str | Path) -> Path:
    out = Path(output_dir) / "capacity_by_machine.csv"
    if not schedule:
        _write_csv([], out)
        return out

    df = pd.DataFrame(
        [
            {
                "work_center_id": s.work_center_id,
                "machine_id": s.machine_id,
                "machine_hours": s.machine_hours,
                "labor_hours": s.labor_hours,
                "operation_count": 1,
            }
            for s in schedule
        ]
    )
    grouped = (
        df.groupby(["work_center_id", "machine_id"], as_index=False)
        .agg(
            machine_hours=("machine_hours", "sum"),
            labor_hours=("labor_hours", "sum"),
            operation_count=("operation_count", "sum"),
        )
        .sort_values(["work_center_id", "machine_id"])
    )
    _write_csv(grouped.to_dict(orient="records"), out)
    return out


def export_procurement_plan(
    recommendations: list[ProcurementRecommendation], output_dir: str | Path
) -> Path:
    out = Path(output_dir) / "procurement_plan.csv"
    rows = [
        {
            "item_id": r.item_id,
            "recommended_qty": r.recommended_qty,
            "required_on_day": r.required_on_day,
            "order_release_day": r.order_release_day,
            "lead_time_days": r.lead_time_days,
            "estimated_cost": r.estimated_cost,
            "reason": r.reason,
        }
        for r in recommendations
    ]
    _write_csv(rows, out)
    return out


def export_exceptions(requirements: list[NetRequirement], output_dir: str | Path) -> Path:
    out = Path(output_dir) / "exceptions.csv"
    rows = [
        {
            "item_id": r.item_id,
            "gross_demand": r.gross_demand,
            "available_supply": r.available_supply,
            "net_shortage": r.net_shortage,
            "exception_type": "SHORTAGE" if r.net_shortage > 0 else "OK",
        }
        for r in requirements
    ]
    _write_csv(rows, out)
    return out
