from pathlib import Path

import pandas as pd

from src.main import PipelineConfig, run_pipeline


def _write_csv(path: Path, rows: list[dict]) -> str:
    pd.DataFrame(rows).to_csv(path, index=False)
    return str(path)


def test_run_pipeline_end_to_end(tmp_path: Path):
    sales = _write_csv(
        tmp_path / "sales.csv",
        [
            {
                "order_id": "SO1",
                "item_id": "FG1",
                "quantity": 10,
                "due_date": "2026-05-10",
                "priority": 1,
            }
        ],
    )
    purchase = _write_csv(
        tmp_path / "purchase.csv",
        [{"po_id": "PO1", "item_id": "RM1", "quantity": 5, "due_date": "2026-05-01"}],
    )
    inventory = _write_csv(
        tmp_path / "inventory.csv",
        [
            {
                "item_id": "RM1",
                "on_hand": 2,
                "safety_stock": 0,
            }
        ],
    )
    items = _write_csv(
        tmp_path / "items.csv",
        [
            {
                "item_id": "RM1",
                "min_purchase_qty": 10,
                "procurement_lead_time_days": 5,
                "lot_size": 5,
                "unit_cost": 10,
            }
        ],
    )
    bom = _write_csv(
        tmp_path / "bom.csv",
        [{"parent_item_id": "FG1", "component_item_id": "RM1", "quantity_per": 2}],
    )
    routing = _write_csv(
        tmp_path / "routing.csv",
        [
            {
                "item_id": "FG1",
                "operation_id": "OP10",
                "work_center_id": "WC1",
                "machine_id": "MC-CUT-01",
                "sequence": 10,
                "setup_hours": 1,
                "run_hours_per_unit": 0.1,
                "labor_hours_per_unit": 0.1,
            }
        ],
    )
    work_centers = _write_csv(
        tmp_path / "work_centers.csv",
        [
            {
                "work_center_id": "WC1",
                "machine_hours_per_day": 8,
                "labor_hours_per_day": 8,
                "machine_hour_cost": 5,
                "labor_hour_cost": 3,
            }
        ],
    )

    outputs = run_pipeline(
        PipelineConfig(
            sales_orders_file=sales,
            purchase_orders_file=purchase,
            inventory_file=inventory,
            items_file=items,
            bom_file=bom,
            routing_file=routing,
            work_centers_file=work_centers,
            output_dir=str(tmp_path / "out"),
        )
    )

    for output in outputs.values():
        assert Path(output).exists()

    assert "capacity_by_machine" in outputs
