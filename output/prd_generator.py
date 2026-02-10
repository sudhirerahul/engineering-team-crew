"""PRD Generator — generates structured Product Requirements Documents from roadmap items."""


class PRDError(Exception):
    pass


PRD_TEMPLATES = {
    "concise": """# {feature_name}

**Problem:** {problem_statement}

**Goals:** {goals}

**Success Metrics:** {success_metrics}

**Acceptance Criteria:**
{acceptance_criteria}

**Risks:** {risks}
""",
    "executive": """# {feature_name} — Executive Brief

## Why This Matters
{problem_statement}

## Business Impact
{goals}

## How We'll Measure Success
{success_metrics}

## Key Risks & Dependencies
{risks}

## Evidence
{evidence}
""",
    "engineering": """# {feature_name} — Engineering PRD

## Problem Statement
{problem_statement}

## Goals & Success Metrics
{goals}

{success_metrics}

## User Flows
{user_flows}

## Acceptance Criteria
{acceptance_criteria}

## Technical Risks & Open Questions
{risks}

## Supporting Evidence
{evidence}
""",
}


class PRDGenerator:
    def __init__(self):
        pass

    def generate_prd(self, feature_name, clusters=None, metrics_report=None,
                     variant="concise"):
        """Generate a PRD for a feature using template + data."""
        if not feature_name:
            raise PRDError("Feature name is required.")

        if variant not in PRD_TEMPLATES:
            raise PRDError(f"Unknown variant '{variant}'. Choose: concise, executive, engineering")

        # Gather evidence from clusters
        evidence_items = []
        problem_hints = []
        if clusters:
            for c in clusters:
                theme = c.theme_name if hasattr(c, "theme_name") else c.get("theme", "")
                if theme.lower().replace("_", " ") in feature_name.lower():
                    quotes = c.sample_quotes if hasattr(c, "sample_quotes") else c.get("sample_quotes", [])
                    sentiment = c.sentiment if hasattr(c, "sentiment") else c.get("sentiment", "neutral")
                    evidence_items.extend([f'"{q}"' for q in quotes[:3]])
                    problem_hints.append(f"Users report {sentiment} sentiment about {theme.replace('_', ' ')}")

        # Gather metric signals
        if metrics_report:
            for t in metrics_report.get("trends", []):
                if t["direction"] == "declining":
                    evidence_items.append(f"Metric {t['kpi']} is {t['direction']} ({t['pct_change']}%)")
                    problem_hints.append(f"{t['kpi']} is trending down")

        problem = "; ".join(problem_hints) if problem_hints else f"Users have identified a need to improve {feature_name.lower()}"
        goals = f"Ship improvements to {feature_name.lower()} that address user pain points and move key metrics"
        success_metrics = "- Improvement in related KPIs\n- Reduction in negative feedback on this theme\n- Increased user satisfaction scores"
        user_flows = "1. User encounters current friction point\n2. User interacts with improved experience\n3. User completes task with less effort"
        acceptance = "- [ ] Core functionality implemented and tested\n- [ ] Edge cases handled gracefully\n- [ ] No regression in existing features\n- [ ] Metrics instrumentation in place"
        risks = "- Scope may expand during implementation\n- Metrics lift may be smaller than projected\n- Dependencies on other teams may delay delivery"
        evidence_str = "\n".join(f"- {e}" for e in evidence_items) if evidence_items else "- No direct evidence linked"

        template = PRD_TEMPLATES[variant]
        prd = template.format(
            feature_name=feature_name,
            problem_statement=problem,
            goals=goals,
            success_metrics=success_metrics,
            user_flows=user_flows,
            acceptance_criteria=acceptance,
            risks=risks,
            evidence=evidence_str,
        )
        return prd

    def generate_prds_for_roadmap(self, roadmap_items, clusters=None,
                                   metrics_report=None, variant="concise"):
        """Generate PRDs for multiple roadmap items."""
        prds = {}
        for item in roadmap_items:
            name = item.feature_name if hasattr(item, "feature_name") else item.get("feature", "Unknown")
            prds[name] = self.generate_prd(name, clusters, metrics_report, variant)
        return prds
