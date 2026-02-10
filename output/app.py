"""Autonomous Product Manager — Gradio UI

Five interconnected tabs that mirror a real PM workflow:
  1. Inputs        – paste feedback + metrics (with sample-data buttons)
  2. Prioritization – score, rank, pin/exclude features
  3. Roadmap       – allocate to sprints, simulate impact
  4. PRDs          – generate PRDs from roadmap items
  5. Audit Trail   – inspect every decision the system made
"""

import sys
import os
import json

import gradio as gr

# ── Ensure output/ is on the path so sibling modules import correctly ────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ═══════════════════════════════════════════════════════════════════════════════
# Theme — dark, minimalist, high-contrast terminal aesthetic
# ═══════════════════════════════════════════════════════════════════════════════

DARK_THEME = gr.themes.Base(
    primary_hue=gr.themes.Color(
        c50="#eef2ff", c100="#e0e7ff", c200="#c7d2fe", c300="#a5b4fc",
        c400="#818cf8", c500="#6366f1", c600="#4f46e5", c700="#4338ca",
        c800="#3730a3", c900="#312e81", c950="#1e1b4b",
    ),
    secondary_hue=gr.themes.Color(
        c50="#f5f3ff", c100="#ede9fe", c200="#ddd6fe", c300="#c4b5fd",
        c400="#a78bfa", c500="#8b5cf6", c600="#7c3aed", c700="#6d28d9",
        c800="#5b21b6", c900="#4c1d95", c950="#2e1065",
    ),
    neutral_hue=gr.themes.Color(
        c50="#f8fafc", c100="#f1f5f9", c200="#e2e8f0", c300="#cbd5e1",
        c400="#94a3b8", c500="#64748b", c600="#475569", c700="#334155",
        c800="#1e293b", c900="#0f172a", c950="#0b0f14",
    ),
    font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
    font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "Menlo", "monospace"],
).set(
    # ── Global surface ────────────────────────────────────────────────
    body_background_fill="#0b0f14",
    body_background_fill_dark="#0b0f14",
    body_text_color="#cbd5e1",
    body_text_color_dark="#cbd5e1",
    body_text_color_subdued="#64748b",
    body_text_color_subdued_dark="#64748b",

    # ── Blocks / panels ──────────────────────────────────────────────
    block_background_fill="#0f172a",
    block_background_fill_dark="#0f172a",
    block_border_color="#1e293b",
    block_border_color_dark="#1e293b",
    block_border_width="1px",
    block_label_text_color="#94a3b8",
    block_label_text_color_dark="#94a3b8",
    block_title_text_color="#e2e8f0",
    block_title_text_color_dark="#e2e8f0",
    block_shadow="none",
    block_shadow_dark="none",
    panel_background_fill="#0f172a",
    panel_background_fill_dark="#0f172a",
    panel_border_color="#1e293b",
    panel_border_color_dark="#1e293b",

    # ── Inputs ────────────────────────────────────────────────────────
    input_background_fill="#111827",
    input_background_fill_dark="#111827",
    input_border_color="#1e293b",
    input_border_color_dark="#1e293b",
    input_border_color_focus="#6366f1",
    input_border_color_focus_dark="#6366f1",
    input_placeholder_color="#475569",
    input_placeholder_color_dark="#475569",

    # ── Buttons ───────────────────────────────────────────────────────
    button_primary_background_fill="#6366f1",
    button_primary_background_fill_dark="#6366f1",
    button_primary_background_fill_hover="#818cf8",
    button_primary_background_fill_hover_dark="#818cf8",
    button_primary_text_color="#ffffff",
    button_primary_text_color_dark="#ffffff",
    button_primary_border_color="#6366f1",
    button_primary_border_color_dark="#6366f1",

    button_secondary_background_fill="#1e293b",
    button_secondary_background_fill_dark="#1e293b",
    button_secondary_background_fill_hover="#334155",
    button_secondary_background_fill_hover_dark="#334155",
    button_secondary_text_color="#a5b4fc",
    button_secondary_text_color_dark="#a5b4fc",
    button_secondary_border_color="#334155",
    button_secondary_border_color_dark="#334155",

    # ── Backgrounds ───────────────────────────────────────────────────
    background_fill_primary="#0f172a",
    background_fill_primary_dark="#0f172a",
    background_fill_secondary="#111827",
    background_fill_secondary_dark="#111827",

    # ── Borders ───────────────────────────────────────────────────────
    border_color_primary="#1e293b",
    border_color_primary_dark="#1e293b",
    border_color_accent="#6366f1",
    border_color_accent_dark="#6366f1",
    color_accent="#6366f1",
    color_accent_soft="#1e1b4b",
    color_accent_soft_dark="#1e1b4b",
    shadow_drop="none",
    shadow_drop_lg="none",
    shadow_spread="0px",
    shadow_spread_dark="0px",

    # ── Sliders ───────────────────────────────────────────────────────
    slider_color="#6366f1",
    slider_color_dark="#6366f1",

    # ── Code block ────────────────────────────────────────────────────
    code_background_fill="#111827",
    code_background_fill_dark="#111827",

    # ── Links ─────────────────────────────────────────────────────────
    link_text_color="#818cf8",
    link_text_color_dark="#818cf8",
    link_text_color_hover="#a5b4fc",
    link_text_color_hover_dark="#a5b4fc",
    link_text_color_active="#6366f1",
    link_text_color_active_dark="#6366f1",
    link_text_color_visited="#7c3aed",
    link_text_color_visited_dark="#7c3aed",

    # ── Tables / data ─────────────────────────────────────────────────
    table_border_color="#1e293b",
    table_border_color_dark="#1e293b",
    table_even_background_fill="#0f172a",
    table_even_background_fill_dark="#0f172a",
    table_odd_background_fill="#111827",
    table_odd_background_fill_dark="#111827",
    table_row_focus="#1e293b",
    table_row_focus_dark="#1e293b",

    # ── Loader ────────────────────────────────────────────────────────
    loader_color="#6366f1",
    loader_color_dark="#6366f1",

    # ── Errors ────────────────────────────────────────────────────────
    error_background_fill="#1a0a0a",
    error_background_fill_dark="#1a0a0a",
    error_border_color="#7f1d1d",
    error_border_color_dark="#7f1d1d",
    error_text_color="#fca5a5",
    error_text_color_dark="#fca5a5",

    # ── Checkboxes ────────────────────────────────────────────────────
    checkbox_background_color="#111827",
    checkbox_background_color_dark="#111827",
    checkbox_background_color_selected="#6366f1",
    checkbox_background_color_selected_dark="#6366f1",
    checkbox_border_color="#334155",
    checkbox_border_color_dark="#334155",
    checkbox_border_color_focus="#6366f1",
    checkbox_border_color_focus_dark="#6366f1",
    checkbox_label_background_fill="#0f172a",
    checkbox_label_background_fill_dark="#0f172a",
    checkbox_label_text_color="#cbd5e1",
    checkbox_label_text_color_dark="#cbd5e1",
)

# ── Custom CSS for deep-dark refinement ──────────────────────────────────────
CUSTOM_CSS = """
/* ── Root overrides ───────────────────────────────────────────── */
:root {
    --color-accent: #6366f1 !important;
    --color-accent-soft: #4338ca !important;
}

/* ── Base canvas ──────────────────────────────────────────────── */
.gradio-container {
    background: #0b0f14 !important;
    max-width: 1280px !important;
}
.main, .contain {
    background: #0b0f14 !important;
}
footer { display: none !important; }

/* ── Typography ───────────────────────────────────────────────── */
h1, h2, h3, h4 {
    color: #f1f5f9 !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em !important;
}
h1 {
    font-size: 1.6rem !important;
    background: linear-gradient(135deg, #a5b4fc 0%, #818cf8 50%, #8b5cf6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
p, li, span, td, th {
    color: #94a3b8 !important;
}
strong, b {
    color: #e2e8f0 !important;
}
em, i {
    color: #64748b !important;
}
code {
    background: #1e293b !important;
    color: #a5b4fc !important;
    padding: 2px 6px !important;
    border-radius: 4px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85em !important;
}

/* ── Tab bar — control-console mode selector ─────────────────── */
/* Tabs feel like operational modes, not navigation.              */
/* Muted gray inactive · near-white active · thin indigo line.   */
.tab-nav {
    background: #0c1018 !important;
    border-bottom: 1px solid #1a2030 !important;
    gap: 0 !important;
    padding: 0 !important;
}
.tab-nav button {
    background: transparent !important;
    color: #4b5563 !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    border-radius: 0 !important;
    padding: 11px 22px 10px !important;
    font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
    font-weight: 480 !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.01em !important;
    text-transform: none !important;
    transition: color 0.15s ease !important;
    position: relative !important;
}
/* Hover: text lightens subtly, nothing else moves or glows */
.tab-nav button:hover {
    color: #94a3b8 !important;
    background: transparent !important;
}
/* Active: near-white text, thin precise indigo underline, no bg fill */
.tab-nav button.selected {
    color: #e8ecf2 !important;
    font-weight: 540 !important;
    border-bottom: 2px solid #6366f1 !important;
    background: transparent !important;
}
/* Numbered prefix dimming — number reinforces sequence, not importance */
.tab-nav button .tab-num {
    opacity: 0.40 !important;
    font-weight: 420 !important;
    font-variant-numeric: tabular-nums !important;
    margin-right: 2px !important;
}
.tab-nav button.selected .tab-num {
    opacity: 0.50 !important;
}

/* ── Input fields ─────────────────────────────────────────────── */
textarea, input[type="text"] {
    background: #111827 !important;
    border: 1px solid #1e293b !important;
    color: #e2e8f0 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85rem !important;
    transition: border-color 0.2s ease !important;
}
textarea:focus, input[type="text"]:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.15) !important;
    outline: none !important;
}
textarea::placeholder, input::placeholder {
    color: #334155 !important;
    font-style: italic !important;
}

/* ── Labels ───────────────────────────────────────────────────── */
label span {
    color: #94a3b8 !important;
    font-weight: 500 !important;
    font-size: 0.8rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}

/* ── Buttons ──────────────────────────────────────────────────── */
button.primary {
    background: linear-gradient(135deg, #6366f1 0%, #7c3aed 100%) !important;
    border: none !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    text-transform: uppercase !important;
    font-size: 0.8rem !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 8px rgba(99, 102, 241, 0.25) !important;
}
button.primary:hover {
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.4) !important;
    transform: translateY(-1px) !important;
}
button.secondary, button.sm {
    background: #1e293b !important;
    border: 1px solid #334155 !important;
    color: #94a3b8 !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.02em !important;
    transition: all 0.2s ease !important;
}
button.secondary:hover, button.sm:hover {
    background: #334155 !important;
    color: #a5b4fc !important;
    border-color: #475569 !important;
}

/* ── Dropdowns ────────────────────────────────────────────────── */
.wrap-inner, .secondary-wrap {
    background: #111827 !important;
    border-color: #1e293b !important;
}
[data-testid="dropdown"] {
    background: #111827 !important;
}
.dropdown-arrow { color: #64748b !important; }
ul[role="listbox"] {
    background: #111827 !important;
    border: 1px solid #1e293b !important;
}
ul[role="listbox"] li {
    color: #cbd5e1 !important;
}
ul[role="listbox"] li:hover, ul[role="listbox"] li[aria-selected="true"] {
    background: #1e293b !important;
    color: #a5b4fc !important;
}

/* ── Sliders ──────────────────────────────────────────────────── */
input[type="range"] {
    accent-color: #6366f1 !important;
}
.range-slider .thumb {
    background: #6366f1 !important;
    border: 2px solid #818cf8 !important;
}
.range-slider .track-fill {
    background: #6366f1 !important;
}

/* ── Markdown output panels ───────────────────────────────────── */
.prose {
    color: #94a3b8 !important;
}
.prose h2 { color: #e2e8f0 !important; font-size: 1.15rem !important; }
.prose h3 { color: #cbd5e1 !important; font-size: 1rem !important; }
.prose strong { color: #e2e8f0 !important; }
.prose a { color: #818cf8 !important; }
.prose hr {
    border-color: #1e293b !important;
    margin: 1.2rem 0 !important;
}

/* ── Markdown tables ──────────────────────────────────────────── */
.prose table {
    border-collapse: collapse !important;
    width: 100% !important;
    font-size: 0.82rem !important;
    font-family: 'JetBrains Mono', 'Inter', monospace !important;
}
.prose th {
    background: #1e293b !important;
    color: #a5b4fc !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.06em !important;
    padding: 10px 14px !important;
    border-bottom: 2px solid #334155 !important;
    text-align: left !important;
}
.prose td {
    padding: 8px 14px !important;
    border-bottom: 1px solid #1e293b !important;
    color: #cbd5e1 !important;
}
.prose tr:hover td {
    background: rgba(99, 102, 241, 0.04) !important;
}

/* ── Code blocks (audit JSON export) ──────────────────────────── */
.code-block, pre {
    background: #111827 !important;
    border: 1px solid #1e293b !important;
    border-radius: 6px !important;
    color: #a5b4fc !important;
    font-family: 'JetBrains Mono', monospace !important;
}

/* ── Panels / accordions ──────────────────────────────────────── */
.panel, .block {
    border-color: #1e293b !important;
}
.form {
    background: #0f172a !important;
    border: 1px solid #1e293b !important;
}

/* ── Scrollbars (Webkit) ──────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0b0f14; }
::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #334155; }

/* ── Status indicator glow (header) ───────────────────────────── */
.app-title-glow {
    text-shadow: 0 0 20px rgba(99, 102, 241, 0.3);
}
"""

from feedback_analyzer import FeedbackAnalyzer
from metrics_interpreter import MetricsInterpreter
from prioritizer import Prioritizer
from roadmap_generator import RoadmapGenerator
from prd_generator import PRDGenerator
from audit_logger import AuditLogger

# ── Shared state (single-user demo) ─────────────────────────────────────────
fa = FeedbackAnalyzer()
mi = MetricsInterpreter()
pri = Prioritizer()
rg = RoadmapGenerator()
prd_gen = PRDGenerator()
audit = AuditLogger()

# ── Sample data ──────────────────────────────────────────────────────────────

SAMPLE_FEEDBACK = """The app is so slow when loading the dashboard, it takes 10+ seconds
Search results are irrelevant — I can never find what I need
Love the new onboarding flow, very intuitive!
Pricing is way too expensive for small teams
Mobile app crashes every time I try to upload a photo
The integration with Slack is broken again
Too many bugs lately, the product feels unreliable
The UI is confusing, I can't figure out where settings are
I wish there was a dark mode feature
Please add SSO support, security is important for our org
The search filtering is terrible, no way to sort by date
Onboarding tutorial was amazing and got me started quickly
Loading times have gotten worse since the last update
Why is the cheapest plan $50/month? Way too much
Android app is unusable, crashes on every screen
API integration docs are outdated and incorrect
Performance has degraded significantly this quarter
The navigation redesign made everything harder to find
We need better export options, the current ones are limited
Great customer support, very responsive team"""

SAMPLE_METRICS = """{
  "MAU": [12000, 12500, 12200, 11800, 11400, 11000],
  "DAU": [3200, 3300, 3100, 3000, 2900, 2800],
  "retention": [72, 71, 70, 68, 66, 64],
  "NPS": [42, 40, 38, 35, 33, 31],
  "conversion": [4.2, 4.1, 4.0, 3.9, 3.8, 3.7],
  "churn": [3.1, 3.3, 3.5, 3.8, 4.0, 4.3]
}"""

# ═══════════════════════════════════════════════════════════════════════════════
# Tab 1 — Inputs
# ═══════════════════════════════════════════════════════════════════════════════

def load_sample_feedback():
    return SAMPLE_FEEDBACK


def load_sample_metrics():
    return SAMPLE_METRICS


def ingest_all(feedback_text, metrics_text):
    """Process both feedback and metrics in one click."""
    output_parts = []

    # ── Feedback ──────────────────────────────────────────────────────
    if feedback_text and feedback_text.strip():
        try:
            fa.raw_feedback = []  # reset for fresh ingest
            fa.clusters = []
            clusters = fa.ingest_feedback(feedback_text)
            audit.log("feedback_ingested",
                      f"Ingested {len(fa.raw_feedback)} feedback items, found {len(clusters)} themes")
            output_parts.append(f"**Feedback:** {len(fa.raw_feedback)} items ingested, "
                                f"{len(clusters)} themes detected\n")
            for c in clusters:
                output_parts.append(f"- **{c.theme_name}** ({c.sentiment}, weight {c.weight}): {c.summary}")
            if fa.conflicts:
                output_parts.append(f"\n**Conflicts detected:** {len(fa.conflicts)}")
                for conf in fa.conflicts:
                    output_parts.append(f"  - {conf['themes'][0]} ({conf['sentiments'][0]}) "
                                        f"vs {conf['themes'][1]} ({conf['sentiments'][1]})")
        except Exception as e:
            output_parts.append(f"**Feedback Error:** {e}")
    else:
        output_parts.append("_No feedback provided — skipped._")

    output_parts.append("\n---\n")

    # ── Metrics ───────────────────────────────────────────────────────
    if metrics_text and metrics_text.strip():
        try:
            metrics_dict = json.loads(metrics_text)
            mi.accept_metrics(metrics_dict)
            report = mi.get_report()
            audit.log("metrics_loaded",
                      f"Loaded {len(report['kpi_summaries'])} KPIs, confidence={report['confidence_level']}")
            output_parts.append(f"**Metrics:** {len(report['kpi_summaries'])} KPIs loaded "
                                f"(confidence: {report['confidence_level']})\n")
            for s in report["kpi_summaries"]:
                arrow = {"growing": "+", "declining": "-", "stable": "~"}.get(s["direction"], "?")
                output_parts.append(f"- **{s['kpi']}**: latest={s['latest']}, "
                                    f"trend={s['direction']} ({arrow}{abs(s['pct_change'])}%)")
            if report["anomalies"]:
                output_parts.append(f"\n**Anomalies:** {len(report['anomalies'])} detected")
                for a in report["anomalies"]:
                    output_parts.append(f"  - {a['kpi']} period {a['period']}: "
                                        f"{a['from_value']} -> {a['to_value']} ({a['change_pct']}% change)")
            if report["missing_kpis"]:
                output_parts.append(f"\n_Missing KPIs: {', '.join(report['missing_kpis'])}_")
        except json.JSONDecodeError as e:
            output_parts.append(f"**Metrics Error:** Invalid JSON — {e}")
        except Exception as e:
            output_parts.append(f"**Metrics Error:** {e}")
    else:
        output_parts.append("_No metrics provided — skipped._")

    return "\n".join(output_parts)


# ═══════════════════════════════════════════════════════════════════════════════
# Tab 2 — Prioritization
# ═══════════════════════════════════════════════════════════════════════════════

def run_prioritization(framework, w_impact, w_effort, w_confidence):
    """Build features from current clusters/metrics and rank them."""
    if not fa.clusters:
        return "**No feedback clusters yet.** Go to the Inputs tab and ingest feedback first."

    metrics_report = mi.get_report() if mi.kpi_summaries else None
    weights = {"impact": w_impact, "effort": w_effort, "confidence": w_confidence}

    pri.features = []  # reset
    pri.build_features_from_clusters(fa.clusters, metrics_report)

    try:
        ranked = pri.prioritize(framework=framework, weights=weights)
    except Exception as e:
        return f"**Prioritization Error:** {e}"

    audit.log("prioritization_run",
              f"Ranked {len(ranked)} features using {framework}",
              data={"framework": framework, "weights": weights})

    lines = [f"## Ranked Features ({framework})\n"]
    lines.append("| Rank | Feature | Score | Impact | Effort | Confidence | Rationale |")
    lines.append("|------|---------|-------|--------|--------|------------|-----------|")
    for f in ranked:
        d = f.to_dict()
        pin_icon = " (pinned)" if d["pinned"] else ""
        lines.append(f"| {d['rank']} | {d['feature']}{pin_icon} | {d['score']} | "
                     f"{d['impact']} | {d['effort']} | {d['confidence']} | {d['rationale']} |")

    return "\n".join(lines)


def pin_feature(feature_name):
    if not feature_name:
        return "Enter a feature name to pin."
    try:
        pri.pin_feature(feature_name.strip())
        pri.prioritize()  # re-rank
        audit.log("feature_pinned", f"Pinned '{feature_name.strip()}'")
        return f"Pinned **{feature_name.strip()}**. Re-run prioritization to see updated ranks."
    except Exception as e:
        return f"**Error:** {e}"


def exclude_feature(feature_name):
    if not feature_name:
        return "Enter a feature name to exclude."
    try:
        pri.exclude_feature(feature_name.strip())
        pri.prioritize()  # re-rank
        audit.log("feature_excluded", f"Excluded '{feature_name.strip()}'")
        return f"Excluded **{feature_name.strip()}**. Re-run prioritization to see updated ranks."
    except Exception as e:
        return f"**Error:** {e}"


# ═══════════════════════════════════════════════════════════════════════════════
# Tab 3 — Roadmap
# ═══════════════════════════════════════════════════════════════════════════════

def generate_roadmap(team_size, velocity, quarter):
    """Allocate ranked features into sprints."""
    if not pri.ranked:
        return "**No ranked features yet.** Run prioritization first."

    try:
        items = rg.generate_roadmap(pri.ranked, team_size=int(team_size),
                                    velocity=int(velocity), quarter=quarter)
    except Exception as e:
        return f"**Roadmap Error:** {e}"

    audit.log("roadmap_generated",
              f"Generated roadmap: {len(items)} items across sprints",
              data={"team_size": team_size, "velocity": velocity, "quarter": quarter})

    # ── Roadmap table ─────────────────────────────────────────────────
    lines = [f"## {quarter} Roadmap (team={team_size}, velocity={velocity}/sprint)\n"]
    lines.append("| Sprint | Feature | Effort | Lane | Status |")
    lines.append("|--------|---------|--------|------|--------|")
    for item in items:
        d = item.to_dict()
        lines.append(f"| {d['sprint']} | {d['feature']} | {d['effort']} | "
                     f"{d['lane']} | {d['status']} |")

    # ── Impact simulation ─────────────────────────────────────────────
    impacts = rg.simulate_impact()
    if impacts:
        lines.append("\n### Estimated KPI Impact\n")
        lines.append("| Feature | Sprint | Est. KPI Lift (%) | Confidence |")
        lines.append("|---------|--------|-------------------|------------|")
        for imp in impacts:
            lines.append(f"| {imp['feature']} | {imp['sprint']} | "
                         f"+{imp['estimated_kpi_lift_pct']}% | {imp['confidence']} |")

    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# Tab 4 — PRD Generation
# ═══════════════════════════════════════════════════════════════════════════════

def get_feature_choices():
    """Return list of feature names from the current roadmap for the dropdown."""
    if rg.roadmap_items:
        return gr.Dropdown(choices=[item.feature_name for item in rg.roadmap_items],
                           value=rg.roadmap_items[0].feature_name)
    return gr.Dropdown(choices=[], value=None)


def generate_prd(feature_name, variant):
    """Generate a PRD for a roadmap feature. No dict/JSON input required."""
    if not feature_name:
        return "**Select a feature from the dropdown** (generate a roadmap first)."

    clusters = fa.clusters if fa.clusters else None
    metrics_report = mi.get_report() if mi.kpi_summaries else None

    try:
        prd = prd_gen.generate_prd(feature_name, clusters=clusters,
                                   metrics_report=metrics_report, variant=variant)
    except Exception as e:
        return f"**PRD Error:** {e}"

    audit.log("prd_generated", f"Generated {variant} PRD for '{feature_name}'")
    return prd


def generate_all_prds(variant):
    """Generate PRDs for all roadmap items at once."""
    if not rg.roadmap_items:
        return "**No roadmap yet.** Generate a roadmap first."

    clusters = fa.clusters if fa.clusters else None
    metrics_report = mi.get_report() if mi.kpi_summaries else None

    try:
        prds = prd_gen.generate_prds_for_roadmap(
            rg.roadmap_items, clusters=clusters,
            metrics_report=metrics_report, variant=variant)
    except Exception as e:
        return f"**Error:** {e}"

    audit.log("prd_generated", f"Batch-generated {len(prds)} PRDs ({variant})")

    output = []
    for name, prd_text in prds.items():
        output.append(prd_text)
        output.append("\n---\n")
    return "\n".join(output)


# ═══════════════════════════════════════════════════════════════════════════════
# Tab 5 — Audit Trail
# ═══════════════════════════════════════════════════════════════════════════════

def show_audit_trail(filter_type):
    """Show audit log, optionally filtered by action type."""
    if filter_type and filter_type != "all":
        entries = audit.query(action_type=filter_type)
    else:
        entries = audit.get_all()

    if not entries:
        return "_No audit entries yet. Use the other tabs to generate decisions._"

    lines = ["## Audit Trail\n"]
    lines.append("| # | Timestamp | Action | Description |")
    lines.append("|---|-----------|--------|-------------|")
    for i, e in enumerate(entries, 1):
        ts = e["timestamp"][:19]
        lines.append(f"| {i} | {ts} | `{e['action_type']}` | {e['description']} |")

    summary = audit.get_summary()
    lines.append(f"\n**Total entries:** {summary['total_entries']}")
    return "\n".join(lines)


def export_audit_json():
    return audit.export_json()


def show_assumptions():
    assumptions = audit.get_assumptions()
    if not assumptions:
        return "_No assumptions recorded yet._"
    lines = ["## Assumptions Log\n"]
    for a in assumptions:
        lines.append(f"- [{a['timestamp'][:19]}] {a['description']}")
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# Build the Gradio App
# ═══════════════════════════════════════════════════════════════════════════════

# ── JS: wrap numbered tab prefixes in a dimmed <span> ────────────────────────
TAB_NUM_JS = """
() => {
    const style = document.createElement('style');
    style.textContent = '.tab-num { display: inline; }';
    document.head.appendChild(style);
    document.querySelectorAll('.tab-nav button').forEach(btn => {
        const m = btn.textContent.match(/^(\\d+\\.\\s?)(.+)$/);
        if (m) {
            btn.innerHTML = '<span class=\"tab-num\">' + m[1] + '</span>' + m[2];
        }
    });
}
"""

with gr.Blocks(title="Autonomous Product Manager",
               theme=DARK_THEME,
               css=CUSTOM_CSS,
               js=TAB_NUM_JS) as demo:

    gr.Markdown("# Autonomous Product Manager\n"
                "_Decision-support console for Product Managers — ingest signals, "
                "prioritize what matters, plan the roadmap, generate PRDs._")

    # ── Tab 1: Inputs ─────────────────────────────────────────────────
    with gr.Tab("1. Inputs"):
        gr.Markdown("### Paste user feedback and product metrics\n"
                    "Use the sample-data buttons to try the tool quickly.")
        with gr.Row():
            with gr.Column():
                feedback_box = gr.Textbox(
                    label="User Feedback (one item per line)",
                    placeholder="Paste feedback here, one per line...",
                    lines=12,
                )
                sample_fb_btn = gr.Button("Load Sample Feedback", size="sm")
            with gr.Column():
                metrics_box = gr.Textbox(
                    label="Product Metrics (JSON: KPI -> list of period values)",
                    placeholder='{"MAU": [1000, 1100, 1050], "NPS": [40, 38, 35]}',
                    lines=12,
                )
                sample_mt_btn = gr.Button("Load Sample Metrics", size="sm")

        ingest_btn = gr.Button("Ingest & Analyze", variant="primary")
        ingest_output = gr.Markdown(label="Analysis Results")

        sample_fb_btn.click(load_sample_feedback, outputs=feedback_box)
        sample_mt_btn.click(load_sample_metrics, outputs=metrics_box)
        ingest_btn.click(ingest_all, inputs=[feedback_box, metrics_box], outputs=ingest_output)

    # ── Tab 2: Prioritization ─────────────────────────────────────────
    with gr.Tab("2. Prioritization"):
        gr.Markdown("### Score and rank features\n"
                    "Choose a scoring framework and adjust weights. "
                    "Features are built automatically from your feedback clusters.")
        with gr.Row():
            framework_dd = gr.Dropdown(
                choices=["RICE", "WSJF", "custom"],
                value="RICE",
                label="Scoring Framework",
            )
            w_impact = gr.Slider(0, 1, value=0.4, step=0.05, label="Impact Weight")
            w_effort = gr.Slider(0, 1, value=0.3, step=0.05, label="Effort Weight")
            w_confidence = gr.Slider(0, 1, value=0.3, step=0.05, label="Confidence Weight")

        prioritize_btn = gr.Button("Run Prioritization", variant="primary")
        prioritize_output = gr.Markdown(label="Ranked Features")

        with gr.Row():
            with gr.Column():
                pin_name = gr.Textbox(label="Feature name to pin", placeholder="e.g. Improve Performance")
                pin_btn = gr.Button("Pin Feature", size="sm")
                pin_result = gr.Markdown()
            with gr.Column():
                excl_name = gr.Textbox(label="Feature name to exclude", placeholder="e.g. Improve General")
                excl_btn = gr.Button("Exclude Feature", size="sm")
                excl_result = gr.Markdown()

        prioritize_btn.click(
            run_prioritization,
            inputs=[framework_dd, w_impact, w_effort, w_confidence],
            outputs=prioritize_output,
        )
        pin_btn.click(pin_feature, inputs=pin_name, outputs=pin_result)
        excl_btn.click(exclude_feature, inputs=excl_name, outputs=excl_result)

    # ── Tab 3: Roadmap ────────────────────────────────────────────────
    with gr.Tab("3. Roadmap"):
        gr.Markdown("### Allocate features to sprints\n"
                    "Adjust team size and velocity to see how features fit into sprints.")
        with gr.Row():
            team_size_sl = gr.Slider(1, 20, value=5, step=1, label="Team Size")
            velocity_sl = gr.Slider(5, 100, value=20, step=5, label="Sprint Velocity (points)")
            quarter_dd = gr.Dropdown(
                choices=["Q1", "Q2", "Q3", "Q4"],
                value="Q2",
                label="Quarter",
            )

        roadmap_btn = gr.Button("Generate Roadmap", variant="primary")
        roadmap_output = gr.Markdown(label="Sprint Roadmap")

        roadmap_btn.click(
            generate_roadmap,
            inputs=[team_size_sl, velocity_sl, quarter_dd],
            outputs=roadmap_output,
        )

    # ── Tab 4: PRDs ───────────────────────────────────────────────────
    with gr.Tab("4. PRDs"):
        gr.Markdown("### Generate Product Requirements Documents\n"
                    "Select a feature from the roadmap and choose a template variant.\n"
                    "Click **Refresh Feature List** after generating a roadmap.")
        with gr.Row():
            feature_dd = gr.Dropdown(
                choices=[],
                label="Feature (from roadmap)",
                interactive=True,
            )
            variant_dd = gr.Dropdown(
                choices=["concise", "executive", "engineering"],
                value="engineering",
                label="PRD Variant",
            )

        with gr.Row():
            refresh_features_btn = gr.Button("Refresh Feature List", size="sm")
            prd_btn = gr.Button("Generate PRD", variant="primary")
            prd_all_btn = gr.Button("Generate All PRDs", variant="secondary")

        prd_output = gr.Markdown(label="PRD Output")

        # Refresh the feature dropdown from current roadmap state
        refresh_features_btn.click(get_feature_choices, outputs=feature_dd)

        prd_btn.click(generate_prd, inputs=[feature_dd, variant_dd], outputs=prd_output)
        prd_all_btn.click(generate_all_prds, inputs=[variant_dd], outputs=prd_output)

    # ── Tab 5: Audit Trail ────────────────────────────────────────────
    with gr.Tab("5. Audit Trail"):
        gr.Markdown("### Decision log\n"
                    "Every action taken by the system is recorded here.")
        with gr.Row():
            audit_filter = gr.Dropdown(
                choices=["all", "feedback_ingested", "metrics_loaded",
                         "prioritization_run", "feature_pinned", "feature_excluded",
                         "roadmap_generated", "prd_generated", "assumption_recorded"],
                value="all",
                label="Filter by action type",
            )
            audit_btn = gr.Button("Refresh Audit Trail", variant="primary")

        audit_output = gr.Markdown(label="Audit Log")
        audit_btn.click(show_audit_trail, inputs=audit_filter, outputs=audit_output)

        with gr.Row():
            assumptions_btn = gr.Button("Show Assumptions Only", size="sm")
            export_btn = gr.Button("Export as JSON", size="sm")
        assumptions_output = gr.Markdown()
        export_output = gr.Code(label="JSON Export", language="json")

        assumptions_btn.click(show_assumptions, outputs=assumptions_output)
        export_btn.click(export_audit_json, outputs=export_output)


if __name__ == "__main__":
    demo.launch()
