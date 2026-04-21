from datetime import date

from src.data_models import BOMItem, InventoryItem, PurchaseOrder, SalesOrder
from src.mrp import calculate_net_requirements


def test_calculate_net_requirements_with_bom_explosion():
    sales = [SalesOrder(order_id="SO1", item_id="FG1", quantity=10, due_date=date(2026, 5, 1))]
    bom = [BOMItem(parent_item_id="FG1", component_item_id="RM1", quantity_per=2)]
    inventory = [InventoryItem(item_id="RM1", on_hand=5, safety_stock=1)]
    pos = [PurchaseOrder(po_id="PO1", item_id="RM1", quantity=3, due_date=date(2026, 4, 25))]

    result = calculate_net_requirements(sales, inventory, pos, bom)
    rm1 = next(r for r in result if r.item_id == "RM1")

    assert rm1.gross_demand == 20
    assert rm1.available_supply == 7
    assert rm1.net_shortage == 13
