"""
Pydantic models for structured outputs between crew phases.

These models define the contract between the Business Analyst, Engineering Lead,
and the dynamic task creation system.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class MethodSpec(BaseModel):
    """Specification for a single method within a module."""
    name: str = Field(description="Method/function name")
    parameters: str = Field(description="Parameter signature, e.g. '(self, amount: float) -> bool'")
    description: str = Field(description="What this method does")


class ModuleSpec(BaseModel):
    """Specification for a single Python module to be built."""
    module_name: str = Field(description="Filename for the module, e.g. 'inventory.py'")
    class_name: str = Field(description="Primary class name in this module, e.g. 'Inventory'")
    description: str = Field(description="Purpose and responsibility of this module")
    dependencies: List[str] = Field(
        default_factory=list,
        description="List of other module_name values this module imports from"
    )
    methods: List[MethodSpec] = Field(
        default_factory=list,
        description="List of methods/functions this module should expose"
    )


class DesignOutput(BaseModel):
    """Complete system design output from the engineering lead."""
    system_name: str = Field(description="Name of the overall system being built")
    summary: str = Field(description="High-level summary of the system architecture")
    modules: List[ModuleSpec] = Field(description="List of modules to be implemented")
    shared_types: Optional[str] = Field(
        default=None,
        description="Any shared types, enums, or constants used across modules"
    )
    integration_notes: str = Field(
        default="",
        description="Notes on how modules interact with each other"
    )


class RefinedRequirements(BaseModel):
    """Output from the business analyst's requirements refinement."""
    original_requirements: str = Field(description="The original requirements as provided")
    refined_requirements: str = Field(
        description="Clarified and expanded requirements with edge cases"
    )
    non_functional_requirements: List[str] = Field(
        default_factory=list,
        description="Non-functional requirements identified (performance, security, etc.)"
    )
    edge_cases: List[str] = Field(
        default_factory=list,
        description="Edge cases and boundary conditions identified"
    )
    assumptions: List[str] = Field(
        default_factory=list,
        description="Assumptions made during requirements analysis"
    )
