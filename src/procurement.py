from __future__ import annotations

from .data_models import Item, NetRequirement, ProcurementRecommendation


def build_procurement_recommendations(
    requirements: list[NetRequirement],
    items: list[Item],
    required_on_day: int = 0,
) -> list[ProcurementRecommendation]:
    item_index = {item.item_id: item for item in items}
    recs: list[ProcurementRecommendation] = []
    for req in requirements:
        if req.net_shortage <= 0:
            continue
        item = item_index.get(req.item_id, Item(item_id=req.item_id))
        lot = max(1.0, item.lot_size)
        raw_qty = max(req.net_shortage, item.min_purchase_qty or req.net_shortage)
        rounded_qty = ((raw_qty + lot - 1) // lot) * lot
        release_day = required_on_day - item.procurement_lead_time_days
        recs.append(
            ProcurementRecommendation(
                item_id=req.item_id,
                recommended_qty=float(rounded_qty),
                required_on_day=required_on_day,
                order_release_day=release_day,
                lead_time_days=item.procurement_lead_time_days,
                estimated_cost=rounded_qty * item.unit_cost,
                reason="Net shortage from MRP",
            )
        )
    return recs
