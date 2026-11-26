"""Reference community signal aggregation; never confirms a critical alert alone."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import exp


@dataclass(frozen=True)
class Report:
    user_id: str
    medicine_id: str
    region: str
    created_at: datetime
    label: str
    probabilities: dict[str, float]
    text_fingerprint: str


def aggregate(reports: list[Report], medicine_id: str, region: str, *, now: datetime | None = None,
              window: timedelta = timedelta(days=7), min_users: int = 3) -> dict:
    """Count one latest report per user. Return no score when evidence is thin.

    The score is a community signal, not a probability of shortage.
    """
    now = now or datetime.now(timezone.utc)
    eligible = [r for r in reports if r.medicine_id == medicine_id and r.region == region
                and now - window <= r.created_at <= now and r.label in {"NEED", "Available", "NR"}]
    latest = {}
    for row in sorted(eligible, key=lambda x: x.created_at):
        latest[row.user_id] = row
    unique = list(latest.values())
    counts = {label: sum(r.label == label for r in unique) for label in ("NEED", "Available", "NR")}
    relevant = counts["NEED"] + counts["Available"]
    ratio = counts["NEED"] / relevant if relevant else None
    evidence = {"counts": counts, "distinct_users": len(unique), "window_seconds": window.total_seconds(),
                "relevant_report_ratio": ratio,
                "contradiction": 2 * min(counts["NEED"], counts["Available"]) / relevant if relevant else None}
    if len(unique) < min_users or relevant < min_users:
        return {"status": "insufficient_data", "score": None, "evidence": evidence}
    seen = set()
    weighted_need = weighted_available = 0.0
    for row in unique:
        if row.text_fingerprint in seen:
            continue
        seen.add(row.text_fingerprint)
        age = (now - row.created_at).total_seconds()
        weight = exp(-age / max(window.total_seconds() / 2, 1))
        weighted_need += weight * row.probabilities["NEED"]
        weighted_available += weight * row.probabilities["Available"]
    denominator = weighted_need + weighted_available
    if denominator <= 0:
        return {"status": "insufficient_data", "score": None, "evidence": evidence}
    evidence["independent_fingerprints"] = len(seen)
    return {"status": "scored", "score": round(100 * weighted_need / denominator, 2), "evidence": evidence}


def confirmed_critical(community_score: float | None, pharmacy_score: float | None,
                       prescription_score: float | None, *, threshold: float = 80.0) -> bool:
    """An independent stock or demand signal is mandatory for confirmation."""
    independent = [x for x in (pharmacy_score, prescription_score) if x is not None]
    return community_score is not None and community_score >= threshold and bool(independent)
