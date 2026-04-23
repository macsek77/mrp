from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .data_loader import (
    load_items,
    load_bom,
    load_inventory,
    load_purchase_orders,
    load_routing,
    load_sales_orders,
    load_work_centers,
)
from .mrp import calculate_net_requirements
from .procurement import build_procurement_recommendations
from .reporting import (
    export_capacity_by_machine,
    export_capacity_load,
    export_exceptions,
    export_labor_plan,
    export_procurement_plan,
    export_production_plan,
)
from .scheduler import schedule_orders


@dataclass
class PipelineConfig:
    sales_orders_file: str
    purchase_orders_file: str
    inventory_file: str
    items_file: str
    bom_file: str
    routing_file: str
    work_centers_file: str
    output_dir: str = "outputs"
    scheduler_engine: str = "heuristic"


def run_pipeline(config: PipelineConfig) -> dict[str, str]:
    sales_orders = load_sales_orders(config.sales_orders_file)
    purchase_orders = load_purchase_orders(config.purchase_orders_file)
    inventory = load_inventory(config.inventory_file)
    items = load_items(config.items_file)
    bom = load_bom(config.bom_file)
    routing = load_routing(config.routing_file)
    work_centers = load_work_centers(config.work_centers_file)

    requirements = calculate_net_requirements(sales_orders, inventory, purchase_orders, bom)
    schedule = schedule_orders(
        sales_orders, routing, work_centers, engine=config.scheduler_engine
    )
    procurement = build_procurement_recommendations(requirements, items)

    out_dir = Path(config.output_dir)
    generated = {
        "production_plan": str(export_production_plan(schedule, out_dir)),
        "labor_plan": str(export_labor_plan(schedule, out_dir)),
        "capacity_load": str(export_capacity_load(schedule, out_dir)),
        "capacity_by_machine": str(export_capacity_by_machine(schedule, out_dir)),
        "procurement_plan": str(export_procurement_plan(procurement, out_dir)),
        "exceptions": str(export_exceptions(requirements, out_dir)),
    }
    return generated
