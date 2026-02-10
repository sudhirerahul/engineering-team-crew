"""Prioritizer — scores features using RICE/WSJF/custom, supports pinning and sensitivity."""


class PrioritizationError(Exception):
    pass


class PrioritizedFeature:
    def __init__(self, feature_name, impact, effort, confidence, reach=1.0,
                 rationale="", evidence=None):
        self.feature_name = feature_name
        self.impact_score = impact
        self.effort_score = effort
        self.confidence_score = confidence
        self.reach = reach
        self.score = 0.0
        self.rank = 0
        self.rationale = rationale
        self.evidence = evidence or []
        self.pinned = False  # True = force-include
        self.excluded = False  # True = force-exclude

    def to_dict(self):
        return {
            "rank": self.rank,
            "feature": self.feature_name,
            "score": round(self.score, 2),
            "impact": self.impact_score,
            "effort": self.effort_score,
            "confidence": self.confidence_score,
            "rationale": self.rationale,
            "pinned": self.pinned,
            "excluded": self.excluded,
        }


class Prioritizer:
    def __init__(self):
        self.features = []
        self.ranked = []

    def build_features_from_clusters(self, clusters, metrics_report=None):
        """Convert feedback clusters into candidate features for prioritization."""
        self.features = []
        trends = {}
        if metrics_report:
            for t in metrics_report.get("trends", []):
                trends[t["kpi"].lower()] = t

        for cluster in clusters:
            theme = cluster.theme_name if hasattr(cluster, "theme_name") else cluster.get("theme", "unknown")
            weight = cluster.weight if hasattr(cluster, "weight") else cluster.get("weight", 1)
            sentiment = cluster.sentiment if hasattr(cluster, "sentiment") else cluster.get("sentiment", "neutral")
            quotes = cluster.sample_quotes if hasattr(cluster, "sample_quotes") else cluster.get("sample_quotes", [])

            # Heuristic scoring
            impact = min(10, weight * 2)  # More feedback = higher impact
            if sentiment == "negative":
                impact = min(10, impact + 2)  # Negative sentiment = pain point
            effort = 5  # Default medium effort
            confidence = 7 if weight >= 3 else 4  # More evidence = more confidence

            # Boost if metrics support it
            evidence = quotes[:2]
            for kpi, trend in trends.items():
                if theme.lower() in kpi or kpi in theme.lower():
                    if trend["direction"] == "declining":
                        impact = min(10, impact + 2)
                        evidence.append(f"Metric '{trend['kpi']}' declining ({trend['pct_change']}%)")

            feature = PrioritizedFeature(
                feature_name=f"Improve {theme.replace('_', ' ').title()}",
                impact=impact,
                effort=effort,
                confidence=confidence,
                rationale=f"Based on {weight} feedback items ({sentiment} sentiment)",
                evidence=evidence,
            )
            self.features.append(feature)

    def prioritize(self, framework="RICE", weights=None):
        """Score and rank features. Frameworks: RICE, WSJF, custom."""
        if not self.features:
            raise PrioritizationError("No features to prioritize. Ingest feedback first.")

        w = weights or {"impact": 0.4, "effort": 0.3, "confidence": 0.3}

        for f in self.features:
            if f.excluded:
                f.score = -1
                continue

            if framework == "RICE":
                # RICE: (Reach * Impact * Confidence) / Effort
                effort_safe = max(f.effort_score, 1)
                f.score = (f.reach * f.impact_score * f.confidence_score) / effort_safe
            elif framework == "WSJF":
                # WSJF: (Impact + Time Criticality + Risk Reduction) / Effort
                effort_safe = max(f.effort_score, 1)
                f.score = (f.impact_score + f.confidence_score) / effort_safe
            else:
                # Custom weighted score
                wi = w.get("impact", 0.4)
                we = w.get("effort", 0.3)
                wc = w.get("confidence", 0.3)
                effort_inv = 10 - f.effort_score  # Invert effort (lower effort = better)
                f.score = (f.impact_score * wi + effort_inv * we + f.confidence_score * wc)

        # Sort: pinned first, then by score descending, excluded last
        active = [f for f in self.features if not f.excluded]
        pinned = [f for f in active if f.pinned]
        unpinned = [f for f in active if not f.pinned]
        unpinned.sort(key=lambda f: f.score, reverse=True)
        self.ranked = pinned + unpinned

        for i, f in enumerate(self.ranked):
            f.rank = i + 1

        return self.ranked

    def pin_feature(self, feature_name, pin=True):
        for f in self.features:
            if f.feature_name == feature_name:
                f.pinned = pin
                return
        raise PrioritizationError(f"Feature '{feature_name}' not found.")

    def exclude_feature(self, feature_name, exclude=True):
        for f in self.features:
            if f.feature_name == feature_name:
                f.excluded = exclude
                return
        raise PrioritizationError(f"Feature '{feature_name}' not found.")

    def get_ranked_dicts(self):
        return [f.to_dict() for f in self.ranked if not f.excluded]
