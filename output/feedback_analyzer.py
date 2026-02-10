"""Feedback Analyzer — ingests user feedback, clusters into themes, detects conflicts."""

from collections import Counter
from datetime import datetime


class FeedbackError(Exception):
    pass


class FeedbackCluster:
    def __init__(self, theme_name, summary, sample_quotes, sentiment, weight):
        self.theme_name = theme_name
        self.summary = summary
        self.sample_quotes = sample_quotes
        self.sentiment = sentiment  # positive / negative / neutral
        self.weight = weight

    def to_dict(self):
        return {
            "theme": self.theme_name,
            "summary": self.summary,
            "sentiment": self.sentiment,
            "weight": self.weight,
            "sample_quotes": self.sample_quotes[:3],
        }


# Keyword lists for theme detection and sentiment
THEME_KEYWORDS = {
    "performance": ["slow", "fast", "speed", "latency", "lag", "loading", "performance", "timeout"],
    "search": ["search", "find", "filter", "query", "results", "relevance"],
    "onboarding": ["onboard", "signup", "sign up", "register", "getting started", "tutorial", "welcome"],
    "pricing": ["price", "pricing", "cost", "expensive", "cheap", "plan", "subscription", "billing", "payment"],
    "mobile": ["mobile", "app", "ios", "android", "phone", "tablet", "responsive"],
    "integrations": ["integration", "integrate", "api", "connect", "sync", "plugin", "webhook"],
    "reliability": ["bug", "crash", "error", "broken", "down", "outage", "fail", "issue"],
    "ui_ux": ["confusing", "intuitive", "design", "layout", "navigation", "ui", "ux", "interface", "ugly", "beautiful"],
    "features": ["feature", "missing", "need", "want", "wish", "add", "request", "would be nice"],
    "security": ["security", "privacy", "password", "auth", "permission", "access", "encrypt"],
}

POSITIVE_WORDS = {"love", "great", "amazing", "excellent", "good", "nice", "awesome", "fantastic", "helpful", "easy", "fast", "intuitive"}
NEGATIVE_WORDS = {"hate", "bad", "terrible", "awful", "slow", "broken", "confusing", "frustrating", "expensive", "crash", "bug", "error", "ugly", "worst"}


class FeedbackAnalyzer:
    def __init__(self):
        self.raw_feedback = []
        self.clusters = []
        self.conflicts = []

    def ingest_feedback(self, feedback_input):
        """Accept feedback as list of strings, a single multi-line string, or CSV string."""
        if not feedback_input:
            raise FeedbackError("Feedback input is empty.")

        if isinstance(feedback_input, str):
            lines = [line.strip() for line in feedback_input.strip().split("\n") if line.strip()]
        elif isinstance(feedback_input, list):
            lines = [str(item).strip() for item in feedback_input if str(item).strip()]
        else:
            raise FeedbackError(f"Unsupported feedback format: {type(feedback_input)}")

        if not lines:
            raise FeedbackError("No valid feedback items found.")

        self.raw_feedback.extend(lines)
        self._cluster()
        self._detect_conflicts()
        return self.clusters

    def _cluster(self):
        """Group feedback into theme clusters using keyword matching."""
        theme_items = {}
        uncategorized = []

        for feedback in self.raw_feedback:
            lower = feedback.lower()
            matched = False
            for theme, keywords in THEME_KEYWORDS.items():
                if any(kw in lower for kw in keywords):
                    theme_items.setdefault(theme, []).append(feedback)
                    matched = True
                    break
            if not matched:
                uncategorized.append(feedback)

        if uncategorized:
            theme_items["general"] = uncategorized

        self.clusters = []
        for theme, items in theme_items.items():
            sentiment = self._analyze_sentiment(items)
            cluster = FeedbackCluster(
                theme_name=theme,
                summary=f"{len(items)} feedback items about {theme.replace('_', ' ')}",
                sample_quotes=items[:5],
                sentiment=sentiment,
                weight=len(items),
            )
            self.clusters.append(cluster)

        self.clusters.sort(key=lambda c: c.weight, reverse=True)

    def _analyze_sentiment(self, items):
        pos = 0
        neg = 0
        for item in items:
            words = set(item.lower().split())
            pos += len(words & POSITIVE_WORDS)
            neg += len(words & NEGATIVE_WORDS)
        if pos > neg:
            return "positive"
        elif neg > pos:
            return "negative"
        return "neutral"

    def _detect_conflicts(self):
        """Flag clusters with opposing sentiments on related themes."""
        self.conflicts = []
        sentiment_map = {c.theme_name: c.sentiment for c in self.clusters}
        for i, c1 in enumerate(self.clusters):
            for c2 in self.clusters[i + 1:]:
                if c1.sentiment != c2.sentiment and c1.sentiment != "neutral" and c2.sentiment != "neutral":
                    self.conflicts.append({
                        "themes": [c1.theme_name, c2.theme_name],
                        "sentiments": [c1.sentiment, c2.sentiment],
                        "suggestion": "Consider weighting by recency or severity to resolve.",
                    })

    def adjust_cluster_weight(self, theme_name, delta):
        """Upvote (+1) or downvote (-1) a cluster's weight."""
        for cluster in self.clusters:
            if cluster.theme_name == theme_name:
                cluster.weight = max(0, cluster.weight + delta)
                return cluster.weight
        raise FeedbackError(f"Theme '{theme_name}' not found.")

    def get_clusters_as_dicts(self):
        return [c.to_dict() for c in self.clusters]
