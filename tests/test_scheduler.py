from datetime import date

from src.data_models import RoutingOperation, SalesOrder, WorkCenter
from src.scheduler import schedule_orders


def test_scheduler_creates_ordered_operations():
    sales = [SalesOrder(order_id="SO1", item_id="FG1", quantity=10, due_date=date(2026, 5, 2), priority=2)]
    routing = [
        RoutingOperation(
            item_id="FG1",
            operation_id="OP10",
            work_center_id="WC1",
            machine_id="MC-CUT-01",
            sequence=10,
            setup_hours=1,
            run_hours_per_unit=0.5,
            labor_hours_per_unit=0.2,
        ),
        RoutingOperation(
            item_id="FG1",
            operation_id="OP20",
            work_center_id="WC2",
            machine_id="MC-ASM-01",
            sequence=20,
            setup_hours=0.5,
            run_hours_per_unit=0.2,
            labor_hours_per_unit=0.1,
        ),
    ]
    wcs = [
        WorkCenter(work_center_id="WC1", machine_hours_per_day=8, labor_hours_per_day=8),
        WorkCenter(work_center_id="WC2", machine_hours_per_day=8, labor_hours_per_day=8),
    ]

    schedule = schedule_orders(sales, routing, wcs, planning_start=date(2026, 5, 1))

    assert len(schedule) == 2
    assert schedule[0].operation_id == "OP10"
    assert schedule[0].machine_id == "MC-CUT-01"
    assert schedule[1].operation_id == "OP20"
    assert schedule[1].start_day >= schedule[0].end_day


def test_scheduler_cp_sat_creates_ordered_operations():
    sales = [SalesOrder(order_id="SO1", item_id="FG1", quantity=10, due_date=date(2026, 5, 2), priority=2)]
    routing = [
        RoutingOperation(
            item_id="FG1",
            operation_id="OP10",
            work_center_id="WC1",
            machine_id="MC-CUT-01",
            sequence=10,
            setup_hours=1,
            run_hours_per_unit=0.5,
            labor_hours_per_unit=0.2,
        ),
        RoutingOperation(
            item_id="FG1",
            operation_id="OP20",
            work_center_id="WC2",
            machine_id="MC-ASM-01",
            sequence=20,
            setup_hours=0.5,
            run_hours_per_unit=0.2,
            labor_hours_per_unit=0.1,
        ),
    ]
    wcs = [
        WorkCenter(work_center_id="WC1", machine_hours_per_day=8, labor_hours_per_day=8),
        WorkCenter(work_center_id="WC2", machine_hours_per_day=8, labor_hours_per_day=8),
    ]

    schedule = schedule_orders(
        sales, routing, wcs, planning_start=date(2026, 5, 1), engine="cp_sat"
    )

    assert len(schedule) == 2
    assert schedule[0].operation_id == "OP10"
    assert schedule[0].machine_id == "MC-CUT-01"
    assert schedule[1].operation_id == "OP20"
    assert schedule[1].start_day >= schedule[0].end_day
