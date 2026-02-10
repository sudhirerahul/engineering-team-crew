"""Audit Logger — records every PM decision, assumption, and data-flow event with timestamps."""

import json
from datetime import datetime


class AuditError(Exception):
    pass


# Standard action types for filtering / analytics
ACTION_TYPES = {
    "feedback_ingested",
    "metrics_loaded",
    "cluster_weight_adjusted",
    "prioritization_run",
    "feature_pinned",
    "feature_excluded",
    "roadmap_generated",
    "roadmap_item_moved",
    "prd_generated",
    "assumption_recorded",
    "manual_override",
}


class AuditEntry:
    def __init__(self, action_type, description, data=None, assumptions=None):
        self.timestamp = datetime.now().isoformat()
        self.action_type = action_type
        self.description = description
        self.data = data or {}
        self.assumptions = assumptions or []

    def to_dict(self):
        return {
            "timestamp": self.timestamp,
            "action_type": self.action_type,
            "description": self.description,
            "data": self.data,
            "assumptions": self.assumptions,
        }


class AuditLogger:
    def __init__(self):
        self.entries = []

    def log(self, action_type, description, data=None, assumptions=None):
        """Record an action with optional data snapshot and assumptions."""
        if action_type not in ACTION_TYPES:
            # Allow unknown types but mark them
            action_type = f"custom:{action_type}"
        entry = AuditEntry(action_type, description, data, assumptions)
        self.entries.append(entry)
        return entry.to_dict()

    def log_assumption(self, description, context=None):
        """Convenience method: log an assumption the system is making."""
        return self.log(
            "assumption_recorded",
            description,
            data=context or {},
            assumptions=[description],
        )

    # ── Querying ──────────────────────────────────────────────────────

    def query(self, action_type=None, since=None, until=None, keyword=None):
        """Filter log entries by action_type, time range, or keyword in description."""
        results = self.entries

        if action_type:
            results = [e for e in results if e.action_type == action_type]

        if since:
            results = [e for e in results if e.timestamp >= since]

        if until:
            results = [e for e in results if e.timestamp <= until]

        if keyword:
            kw = keyword.lower()
            results = [e for e in results if kw in e.description.lower()]

        return [e.to_dict() for e in results]

    def get_all(self):
        """Return all entries as list of dicts."""
        return [e.to_dict() for e in self.entries]

    def get_assumptions(self):
        """Return only assumption entries."""
        return self.query(action_type="assumption_recorded")

    def get_summary(self):
        """Return a summary: count by action_type + total."""
        counts = {}
        for e in self.entries:
            counts[e.action_type] = counts.get(e.action_type, 0) + 1
        return {
            "total_entries": len(self.entries),
            "by_action_type": counts,
            "first_entry": self.entries[0].timestamp if self.entries else None,
            "last_entry": self.entries[-1].timestamp if self.entries else None,
        }

    # ── Export ─────────────────────────────────────────────────────────

    def export_json(self, indent=2):
        return json.dumps(self.get_all(), indent=indent)

    def export_markdown(self):
        """Export audit trail as a readable Markdown table."""
        if not self.entries:
            return "_No audit entries yet._"

        lines = ["| Timestamp | Action | Description | Assumptions |",
                 "|-----------|--------|-------------|-------------|"]
        for e in self.entries:
            ts = e.timestamp[:19]  # trim microseconds
            assumptions = "; ".join(e.assumptions) if e.assumptions else ""
            lines.append(f"| {ts} | {e.action_type} | {e.description} | {assumptions} |")
        return "\n".join(lines)

    def clear(self):
        """Clear all entries (use with caution)."""
        self.entries = []
