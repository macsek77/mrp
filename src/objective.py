from __future__ import annotations


def balanced_score(
    tardiness_days: int,
    estimated_cost: float,
    utilization: float,
    due_weight: float = 0.45,
    cost_weight: float = 0.30,
    utilization_weight: float = 0.25,
) -> float:
    """
    Lower score is better.
    Utilization contributes inversely (higher utilization decreases score).
    """
    tardiness_penalty = max(0, tardiness_days) * 100.0
    cost_penalty = max(0.0, estimated_cost)
    utilization_bonus = max(0.0, min(1.0, utilization)) * 100.0
    return (due_weight * tardiness_penalty) + (cost_weight * cost_penalty) - (
        utilization_weight * utilization_bonus
    )
