from datetime import datetime, timedelta, timezone

from backend.aiModel.risk_signals.aggregation import Report, aggregate, confirmed_critical


def test_ratio_and_independent_source_gate():
    now = datetime(2026, 11, 25, tzinfo=timezone.utc)
    labels = ["NEED"] * 30 + ["Available"] * 12 + ["NR"] * 8
    reports = [Report(str(i), "med", "Tunis", now - timedelta(hours=1), label,
                      {"NEED": 1.0 if label == "NEED" else 0.0,
                       "Available": 1.0 if label == "Available" else 0.0,
                       "NR": 1.0 if label == "NR" else 0.0}, str(i))
               for i, label in enumerate(labels)]
    result = aggregate(reports, "med", "Tunis", now=now)
    assert result["evidence"]["relevant_report_ratio"] == 30 / 42
    assert result["evidence"]["counts"] == {"NEED": 30, "Available": 12, "NR": 8}
    assert not confirmed_critical(95, None, None)
    assert confirmed_critical(95, 90, None)
