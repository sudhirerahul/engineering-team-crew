"""Metrics Interpreter — normalizes KPIs, extracts trends, detects anomalies."""

import json


class MetricsError(Exception):
    pass


EXPECTED_KPIS = ["MAU", "DAU", "retention", "conversion", "revenue", "churn", "NPS"]


class MetricsInterpreter:
    def __init__(self):
        self.raw_metrics = {}
        self.kpi_summaries = []
        self.trends = []
        self.anomalies = []
        self.missing_kpis = []
        self.confidence_level = "low"

    def accept_metrics(self, metrics_input):
        """Accept metrics as dict (KPI -> list of values) or JSON string."""
        if isinstance(metrics_input, str):
            try:
                metrics_input = json.loads(metrics_input)
            except json.JSONDecodeError:
                raise MetricsError("Invalid JSON format for metrics.")

        if not isinstance(metrics_input, dict):
            raise MetricsError(f"Expected dict, got {type(metrics_input).__name__}")

        for kpi, values in metrics_input.items():
            if not isinstance(values, list) or not values:
                raise MetricsError(f"KPI '{kpi}' must have a non-empty list of values.")
            if not all(isinstance(v, (int, float)) for v in values):
                raise MetricsError(f"KPI '{kpi}' values must be numeric.")

        self.raw_metrics = metrics_input
        self._analyze()

    def _analyze(self):
        self.kpi_summaries = []
        self.trends = []
        self.anomalies = []

        for kpi, values in self.raw_metrics.items():
            # Normalize to 0-100
            min_v = min(values)
            max_v = max(values)
            if max_v == min_v:
                normalized = [50.0] * len(values)
            else:
                normalized = [round((v - min_v) / (max_v - min_v) * 100, 1) for v in values]

            # Trend
            first, last = values[0], values[-1]
            if first == 0:
                pct_change = 0.0
            else:
                pct_change = round((last - first) / abs(first) * 100, 1)

            if pct_change > 5:
                direction = "growing"
            elif pct_change < -5:
                direction = "declining"
            else:
                direction = "stable"

            summary = {
                "kpi": kpi,
                "latest": values[-1],
                "normalized_latest": normalized[-1],
                "direction": direction,
                "pct_change": pct_change,
                "periods": len(values),
            }
            self.kpi_summaries.append(summary)
            self.trends.append({"kpi": kpi, "direction": direction, "pct_change": pct_change})

            # Anomaly detection: >20% change in single period
            for i in range(1, len(values)):
                prev = values[i - 1]
                if prev == 0:
                    continue
                period_change = abs((values[i] - prev) / prev * 100)
                if period_change > 20:
                    self.anomalies.append({
                        "kpi": kpi,
                        "period": i,
                        "change_pct": round(period_change, 1),
                        "from_value": prev,
                        "to_value": values[i],
                    })

        # Missing KPIs
        provided = set(self.raw_metrics.keys())
        self.missing_kpis = [kpi for kpi in EXPECTED_KPIS if kpi not in provided]

        # Confidence
        coverage = len(provided) / max(len(EXPECTED_KPIS), 1)
        if coverage >= 0.7:
            self.confidence_level = "high"
        elif coverage >= 0.4:
            self.confidence_level = "medium"
        else:
            self.confidence_level = "low"

    def get_report(self):
        return {
            "kpi_summaries": self.kpi_summaries,
            "trends": self.trends,
            "anomalies": self.anomalies,
            "missing_kpis": self.missing_kpis,
            "confidence_level": self.confidence_level,
        }
