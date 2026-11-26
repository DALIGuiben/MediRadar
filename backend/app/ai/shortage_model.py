"""Deterministic, evidence-backed shortage assessment policy (v1)."""

POLICY_VERSION = "evidence-average-v1"


def assess_evidence(*, stock: dict, community: dict, demand: dict,
                    min_stock_reports: int, min_community_reports: int,
                    min_demand_records: int,
                    weights: dict[str, float] | None = None) -> dict:
    """Score only sufficiently observed source groups; missing is never zero stock."""
    components: list[tuple[str, float]] = []
    explanations: list[str] = []
    if stock["reports"] >= min_stock_reports:
        components.append(("stock", stock["low_stock"] / stock["reports"] * 100))
        explanations.append(f"Stock : {stock['low_stock']} pharmacies déclarent un stock faible ou nul sur {stock['reports']} déclarantes.")
    else:
        explanations.append(f"Stock : données insuffisantes ({stock['reports']}/{min_stock_reports} pharmacies déclarantes).")

    if community["independent_reports"] >= min_community_reports:
        need = community["independent_reports"] + community.get("need_confirmations", 0)
        available = community.get("availability_reports", 0) + community["availability_confirmations"]
        contrary = community.get("contrary_confirmations", 0)
        components.append(("community", need / max(need + available + contrary, 1) * 100))
        explanations.append(f"Communauté : {community['independent_reports']} auteurs distincts signalent un besoin, {community.get('need_confirmations', 0)} confirmations du besoin, {community.get('availability_reports', 0)} auteurs une disponibilité, {community['availability_confirmations']} confirmations de disponibilité et {contrary} confirmations contradictoires.")
    else:
        explanations.append(f"Communauté : données insuffisantes ({community['independent_reports']}/{min_community_reports} auteurs distincts).")

    if demand["current"] >= min_demand_records and demand["previous"] > 0:
        growth = max(0.0, (demand["current"] - demand["previous"]) / demand["previous"] * 100)
        components.append(("demand", min(growth, 100.0)))
        explanations.append(f"Demandes de prescription : {demand['current']} sur la période contre {demand['previous']} sur la période précédente ({growth:.0f}% de hausse mesurée, plafonnée à 100%).")
    else:
        explanations.append("Demandes de prescription : comparaison insuffisante pour mesurer une hausse.")

    if len(components) < 2:
        return {"status": "insufficient_data", "risk_score": None, "level": None,
                "components": dict(components), "explanation": explanations}

    configured_weights = weights or {"stock": 0.50, "community": 0.25, "demand": 0.25}
    total_weight = sum(configured_weights.get(name, 0) for name, _ in components)
    if total_weight <= 0:
        return {"status": "insufficient_data", "risk_score": None, "level": None,
                "components": dict(components), "explanation": explanations}
    score = round(sum(value * configured_weights.get(name, 0) for name, value in components) / total_weight)
    level = "critical" if score >= 85 else "high" if score >= 65 else "moderate" if score >= 35 else "low"
    explanations.append(f"Indice indicatif : {score}/100 ({len(components)} sources suffisamment documentées). Il s'agit d'un signal à vérifier, pas d'une rupture confirmée.")
    return {"status": "assessed", "risk_score": score, "level": level,
            "components": dict(components), "weights": configured_weights, "explanation": explanations}
