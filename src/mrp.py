from __future__ import annotations

from collections import defaultdict

from .data_models import BOMItem, InventoryItem, NetRequirement, PurchaseOrder, SalesOrder


def explode_bom(
    item_id: str,
    quantity: float,
    bom_index: dict[str, list[BOMItem]],
    exploded: dict[str, float],
) -> None:
    components = bom_index.get(item_id, [])
    if not components:
        exploded[item_id] += quantity
        return
    for line in components:
        explode_bom(line.component_item_id, quantity * line.quantity_per, bom_index, exploded)


def calculate_net_requirements(
    sales_orders: list[SalesOrder],
    inventory: list[InventoryItem],
    purchase_orders: list[PurchaseOrder],
    bom_items: list[BOMItem],
) -> list[NetRequirement]:
    bom_index: dict[str, list[BOMItem]] = defaultdict(list)
    for row in bom_items:
        bom_index[row.parent_item_id].append(row)

    gross_demand: dict[str, float] = defaultdict(float)
    for so in sales_orders:
        exploded: dict[str, float] = defaultdict(float)
        explode_bom(so.item_id, so.quantity, bom_index, exploded)
        for comp, qty in exploded.items():
            gross_demand[comp] += qty

    supply: dict[str, float] = defaultdict(float)
    for inv in inventory:
        supply[inv.item_id] += max(0.0, inv.on_hand - inv.safety_stock)
    for po in purchase_orders:
        supply[po.item_id] += po.quantity

    all_items = set(gross_demand) | set(supply)
    requirements: list[NetRequirement] = []
    for item_id in sorted(all_items):
        gross = gross_demand.get(item_id, 0.0)
        available = supply.get(item_id, 0.0)
        requirements.append(
            NetRequirement(
                item_id=item_id,
                gross_demand=gross,
                available_supply=available,
                net_shortage=max(0.0, gross - available),
            )
        )
    return requirements
