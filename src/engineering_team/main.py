#!/usr/bin/env python
import sys
import warnings
import os

# Patch Code Interpreter tool to make libraries_used optional (fixes validation errors)
import engineering_team.code_interpreter_patch  # noqa: F401

from engineering_team.crew import EngineeringTeam
from engineering_team.models import DesignOutput, RefinedRequirements

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# Create output directory if it doesn't exist
os.makedirs('output', exist_ok=True)

# ============================================================================
# REQUIREMENTS - Replace this with any system you want to build
# ============================================================================

requirements = """
Build the backend for "Autonomous Product Manager" — a decision-support application that simulates
the reasoning of a senior product manager. Given user feedback, product usage metrics, and business
constraints, the system produces a prioritized product roadmap, structured PRDs, and transparent
prioritization decisions with rationale. This system assists human PMs — it does NOT make autonomous
product commitments. The final deliverable must be a runnable Gradio app.

====================================
BACKEND MODULES
====================================

1. FEEDBACK ANALYZER (feedback_analyzer.py, class FeedbackAnalyzer):
   - Ingest user feedback as free text, structured dicts, or CSV-formatted strings.
   - Cluster feedback into themes using keyword/phrase matching (no ML needed — use simple
     TF-IDF-like word frequency or keyword grouping).
   - Each cluster has: theme_name, summary, sample_quotes (list of original feedback strings),
     sentiment (positive/negative/neutral based on keyword lists), weight (count of feedback items).
   - Detect conflicting feedback: if two clusters have opposing sentiments on related themes,
     flag them as conflicts with a reconciliation suggestion (e.g., "weight by recency").
   - Support upvote/downvote on clusters to adjust weights.
   - Raise FeedbackError for empty input, invalid format, etc.

2. METRICS INTERPRETER (metrics_interpreter.py, class MetricsInterpreter):
   - Accept product metrics as a dict of KPI name -> list of periodic values
     (e.g., {{"MAU": [1000, 1050, 1100], "retention": [0.85, 0.82, 0.80]}}).
   - Normalize all metrics to 0-100 scale for comparison.
   - Extract trends: for each KPI, compute direction (growing/declining/stable) and
     percent change over the period.
   - Detect anomalies: flag any KPI with >20% change in a single period.
   - Identify missing KPIs: given a list of expected KPIs, report which are missing
     and apply conservative defaults (e.g., assume flat trend).
   - Return a MetricsReport with: kpi_summaries (list), trends, anomalies, missing_kpis,
     confidence_level (high/medium/low based on data completeness).
   - Raise MetricsError for invalid data formats.

3. PRIORITIZER (prioritizer.py, class Prioritizer):
   - Accept feedback clusters (from FeedbackAnalyzer) and metrics report (from MetricsInterpreter)
     plus business constraints (team_size, max_velocity_points_per_sprint, strategic_priorities
     list like ["growth", "retention", "revenue"], quarter target like "Q2").
   - Support multiple frameworks: RICE (Reach, Impact, Confidence, Effort) and
     WSJF (Weighted Shortest Job First) and custom weights.
   - For each candidate feature (derived from feedback clusters), compute a priority score.
     Scoring must be deterministic given the same inputs.
   - Return a PrioritizedList: list of PrioritizedFeature objects, each with:
     feature_name, score, impact_score, effort_score, confidence_score, rank,
     rationale (human-readable string explaining why this rank),
     evidence (list of feedback snippets and metric signals that support it).
   - Support pinning: user can force-include or force-exclude features; pinned items
     are preserved across re-runs.
   - Support sensitivity analysis: given adjusted weights, re-rank and return new order.
   - Raise PrioritizationError for invalid constraints or empty input.

4. ROADMAP GENERATOR (roadmap_generator.py, class RoadmapGenerator):
   - Accept a PrioritizedList and business constraints (team_size, velocity, quarter).
   - Map top-ranked features into sprints/quarters based on effort estimates and team capacity.
   - Each RoadmapItem has: feature_name, sprint/quarter, estimated_effort_points,
     priority_lane (P0/P1/P2), dependencies (list of other feature names), status (planned/in_progress/done).
   - Support moving items between sprints (replan).
   - Support "Simulate Impact": given the roadmap, project estimated KPI deltas using simple
     heuristics (e.g., if a growth feature ships, MAU increases by impact_score * scaling_factor).
   - Respect constraints: if total effort in a sprint exceeds velocity, overflow to next sprint.
   - Version roadmaps: each generation creates a snapshot with a version number and timestamp.
   - Raise RoadmapError for capacity overflow with no solution, missing data, etc.

5. PRD GENERATOR (prd_generator.py, class PRDGenerator):
   - Accept one or more RoadmapItems plus the feedback clusters and metrics that support them.
   - Generate a structured PRD for each item containing:
     summary, problem_statement, goals_and_success_metrics, user_flows (list of steps),
     acceptance_criteria (list), risks_and_open_questions (list), evidence_links (feedback/metric refs).
   - Support multiple variants: "concise" (1-page), "executive" (business-focused),
     "engineering" (technical detail).
   - PRDs are generated using string templates filled with data — no LLM calls needed.
   - Support export as Markdown string.
   - Raise PRDError for missing required fields.

6. AUDIT LOGGER (audit_logger.py, class AuditLogger):
   - Track all system actions: feedback ingestion, metrics analysis, prioritization runs,
     roadmap generations, PRD generations, user overrides (pins, weight changes, manual moves).
   - Each AuditEntry has: timestamp (datetime), action_type, agent (which module),
     inputs_summary (brief), outputs_summary (brief), assumptions_made (list of strings).
   - Support querying audit log by action_type or time range.
   - Support exporting the full audit log as a list of dicts (for CSV/JSON export).
   - Track unresolved contradictions and confidence scores.

====================================
CROSS-CUTTING CONCERNS
====================================
- Each module raises its own custom exceptions (FeedbackError, MetricsError, PrioritizationError,
  RoadmapError, PRDError, AuditError).
- All scoring is deterministic: same inputs always produce same outputs.
- No LLM calls — all text generation uses string templates and data formatting.
- All date/time handling uses datetime objects.
- Modules communicate via well-defined data classes or dicts — no direct cross-module imports
  except through the public interfaces defined above.
- The system must work with sample data without any external API dependencies.

====================================
GRADIO UI REQUIREMENTS
====================================
The Frontend Engineer must build a Gradio app (app.py) with these tabs:

Tab 1 — INPUTS:
- Text area for user feedback (paste or type).
- Text area for product metrics (JSON format).
- Controls for business constraints: team_size (number), velocity (number),
  strategic_priorities (checkboxes: growth, retention, revenue), quarter (dropdown: Q1-Q4).
- "Ingest & Analyze" button.
- Shows: processed feedback clusters, metrics summary, any flagged conflicts or missing data.

Tab 2 — PRIORITIZATION:
- Dropdown to select framework (RICE / WSJF / Custom).
- "Generate Priorities" button.
- Displays ranked feature list with scores and rationale.
- Sliders for weight adjustment (impact, effort, confidence) with live re-ranking.
- Pin/unpin checkboxes per feature.

Tab 3 — ROADMAP:
- Shows sprint-by-sprint feature allocation.
- "Generate Roadmap" button.
- "Simulate Impact" button showing projected KPI changes.
- Version history dropdown to compare roadmap snapshots.

Tab 4 — PRDs:
- Select features from roadmap.
- Choose variant (concise/executive/engineering).
- "Generate PRD" button.
- Displays formatted PRD with copy/export option.

Tab 5 — AUDIT:
- Full audit log table.
- Filter by action type.
- Export button.
"""


def run():
    """
    Run the engineering team crew in two phases:
    Phase 1: Business analyst refines requirements, engineering lead designs modules
    Phase 2: Dynamically create coding + testing tasks for each module, then frontend
    """
    inputs = {
        'requirements': requirements,
    }

    team = EngineeringTeam()

    # ========================================================================
    # PHASE 1: Requirements Analysis + System Design
    # ========================================================================
    print("\n" + "=" * 70)
    print("  PHASE 1: Requirements Analysis & System Design")
    print("=" * 70 + "\n")

    phase1_result = team.crew().kickoff(inputs=inputs)

    # Extract structured outputs from Phase 1
    design_output = None
    refined_requirements_text = ""

    # Check individual task outputs for pydantic models
    for task_output in phase1_result.tasks_output:
        if task_output.pydantic and isinstance(task_output.pydantic, DesignOutput):
            design_output = task_output.pydantic
        elif task_output.pydantic and isinstance(task_output.pydantic, RefinedRequirements):
            refined_requirements_text = task_output.pydantic.refined_requirements

    # Fallback: try the crew result directly (last task's output)
    if design_output is None:
        if phase1_result.pydantic and isinstance(phase1_result.pydantic, DesignOutput):
            design_output = phase1_result.pydantic
        else:
            print("ERROR: Failed to get structured design output from Phase 1.")
            print("Raw output (first 500 chars):", phase1_result.raw[:500])
            sys.exit(1)

    # Fallback for refined requirements
    if not refined_requirements_text:
        refined_requirements_text = requirements

    # Print design summary
    print("\n" + "=" * 70)
    print(f"  Design: {design_output.system_name}")
    print(f"  Modules to build: {len(design_output.modules)}")
    for mod in design_output.modules:
        deps = f" (depends on: {', '.join(mod.dependencies)})" if mod.dependencies else ""
        print(f"    - {mod.module_name} [{mod.class_name}]{deps}")
        for method in mod.methods:
            print(f"        {method.name}{method.parameters}")
    print("=" * 70 + "\n")

    # ========================================================================
    # PHASE 2: Dynamic Implementation, Testing & Frontend
    # ========================================================================
    print("\n" + "=" * 70)
    print("  PHASE 2: Implementation, Testing & Frontend Integration")
    print(f"  Creating {len(design_output.modules)} coding tasks + "
          f"{len(design_output.modules)} test tasks + 1 frontend task")
    print("=" * 70 + "\n")

    impl_crew = team.build_implementation_crew(
        design=design_output,
        refined_requirements=refined_requirements_text,
    )

    impl_crew.kickoff()

    # ========================================================================
    # DONE
    # ========================================================================
    print("\n" + "=" * 70)
    print("  Engineering Team Complete!")
    print(f"  Output files in: output/")
    for mod in design_output.modules:
        print(f"    - {mod.module_name}")
        print(f"    - test_{mod.module_name}")
    print(f"    - app.py")
    print(f"    - system_design.json")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    run()
