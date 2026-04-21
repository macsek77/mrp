from __future__ import annotations

from .data_models import InventoryItem, NetRequirement, ProcurementRecommendation


def build_procurement_recommendations(
    requirements: list[NetRequirement],
    inventory_items: list[InventoryItem],
    required_on_day: int = 0,
) -> list[ProcurementRecommendation]:
    inv_index = {inv.item_id: inv for inv in inventory_items}
    recs: list[ProcurementRecommendation] = []
    for req in requirements:
        if req.net_shortage <= 0:
            continue
        inv = inv_index.get(req.item_id, InventoryItem(item_id=req.item_id, on_hand=0.0))
        lot = max(1.0, inv.lot_size)
        raw_qty = max(req.net_shortage, inv.reorder_qty or req.net_shortage)
        rounded_qty = ((raw_qty + lot - 1) // lot) * lot
        release_day = required_on_day - inv.lead_time_days
        recs.append(
            ProcurementRecommendation(
                item_id=req.item_id,
                recommended_qty=float(rounded_qty),
                required_on_day=required_on_day,
                order_release_day=release_day,
                lead_time_days=inv.lead_time_days,
                estimated_cost=rounded_qty * inv.unit_cost,
                reason="Net shortage from MRP",
            )
        )
    return recs
