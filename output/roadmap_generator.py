"""Roadmap Generator — maps prioritized features into sprints with capacity constraints."""

from datetime import datetime
import copy


class RoadmapError(Exception):
    pass


class RoadmapItem:
    def __init__(self, feature_name, sprint, effort_points, priority_lane="P1",
                 dependencies=None, status="planned"):
        self.feature_name = feature_name
        self.sprint = sprint
        self.effort_points = effort_points
        self.priority_lane = priority_lane
        self.dependencies = dependencies or []
        self.status = status

    def to_dict(self):
        return {
            "feature": self.feature_name,
            "sprint": self.sprint,
            "effort": self.effort_points,
            "lane": self.priority_lane,
            "dependencies": self.dependencies,
            "status": self.status,
        }


class RoadmapGenerator:
    def __init__(self):
        self.roadmap_items = []
        self.versions = []

    def generate_roadmap(self, ranked_features, team_size=5, velocity=20, quarter="Q2"):
        """Allocate features to sprints based on effort and team capacity."""
        if not ranked_features:
            raise RoadmapError("No features to plan. Run prioritization first.")

        self.roadmap_items = []
        sprint_num = 1
        sprint_capacity = velocity
        sprint_label = f"{quarter}-Sprint-{sprint_num}"

        for feature in ranked_features:
            effort = feature.effort_score if hasattr(feature, "effort_score") else feature.get("effort", 5)
            name = feature.feature_name if hasattr(feature, "feature_name") else feature.get("feature", "Unknown")
            rank = feature.rank if hasattr(feature, "rank") else feature.get("rank", 99)

            # Determine priority lane from rank
            if rank <= 2:
                lane = "P0"
            elif rank <= 5:
                lane = "P1"
            else:
                lane = "P2"

            # If doesn't fit in current sprint, move to next
            if effort > sprint_capacity:
                sprint_num += 1
                sprint_capacity = velocity
                sprint_label = f"{quarter}-Sprint-{sprint_num}"

            item = RoadmapItem(
                feature_name=name,
                sprint=sprint_label,
                effort_points=effort,
                priority_lane=lane,
            )
            self.roadmap_items.append(item)
            sprint_capacity -= effort

        # Save version snapshot
        self._save_version()
        return self.roadmap_items

    def move_item(self, feature_name, new_sprint):
        """Move an item to a different sprint."""
        for item in self.roadmap_items:
            if item.feature_name == feature_name:
                item.sprint = new_sprint
                self._save_version()
                return item.to_dict()
        raise RoadmapError(f"Feature '{feature_name}' not found in roadmap.")

    def simulate_impact(self, metrics_report=None):
        """Estimate KPI impact of shipping the roadmap."""
        impacts = []
        for item in self.roadmap_items:
            if item.status == "planned" and item.priority_lane in ("P0", "P1"):
                # Simple heuristic: effort * scaling factor
                scaling = {"P0": 1.5, "P1": 1.0, "P2": 0.5}
                estimated_lift = round(item.effort_points * scaling.get(item.priority_lane, 1.0) * 0.5, 1)
                impacts.append({
                    "feature": item.feature_name,
                    "sprint": item.sprint,
                    "estimated_kpi_lift_pct": estimated_lift,
                    "confidence": "medium",
                })
        return impacts

    def _save_version(self):
        snapshot = {
            "version": len(self.versions) + 1,
            "timestamp": datetime.now().isoformat(),
            "items": [item.to_dict() for item in self.roadmap_items],
        }
        self.versions.append(snapshot)

    def get_roadmap_dicts(self):
        return [item.to_dict() for item in self.roadmap_items]

    def get_versions(self):
        return self.versions
