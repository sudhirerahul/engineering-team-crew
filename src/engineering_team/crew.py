from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from typing import List

from engineering_team.models import DesignOutput, RefinedRequirements, ModuleSpec


@CrewBase
class EngineeringTeam():
    """EngineeringTeam crew - two-phase: analysis/design then dynamic implementation."""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    # ================================================================
    # AGENTS (all from YAML)
    # ================================================================

    @agent
    def business_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['business_analyst'],
            verbose=True,
        )

    @agent
    def engineering_lead(self) -> Agent:
        return Agent(
            config=self.agents_config['engineering_lead'],
            verbose=True,
        )

    @agent
    def backend_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config['backend_engineer'],
            verbose=True,
            allow_code_execution=True,
            code_execution_mode="safe",
            max_execution_time=500,
            max_retry_limit=3,
        )

    @agent
    def frontend_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config['frontend_engineer'],
            verbose=True,
        )

    @agent
    def qa_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config['qa_engineer'],
            verbose=True,
            allow_code_execution=True,
            code_execution_mode="safe",
            max_execution_time=500,
            max_retry_limit=3,
        )

    # ================================================================
    # PHASE 1 TASKS (from YAML - static)
    # ================================================================

    @task
    def requirements_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['requirements_analysis_task'],
            output_pydantic=RefinedRequirements,
        )

    @task
    def design_task(self) -> Task:
        return Task(
            config=self.tasks_config['design_task'],
            output_pydantic=DesignOutput,
            output_file='output/system_design.json',
        )

    # ================================================================
    # PHASE 1 CREW (static, @crew-decorated)
    # ================================================================

    @crew
    def crew(self) -> Crew:
        """Phase 1 crew: business analyst refines requirements, engineering lead designs modules."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )

    # ================================================================
    # PHASE 2: DYNAMIC TASK CREATION
    # ================================================================

    def build_implementation_crew(self, design: DesignOutput,
                                  refined_requirements: str) -> Crew:
        """Build Phase 2 crew dynamically from the engineering lead's design output.

        Creates one coding task + one test task per module (topologically sorted),
        followed by a frontend integration task.
        """
        be_agent = self.backend_engineer()
        fe_agent = self.frontend_engineer()
        qa_agent = self.qa_engineer()

        all_tasks: List[Task] = []
        code_tasks: List[Task] = []

        # Sort modules so dependencies are built first
        sorted_modules = self._topological_sort(design.modules)

        for module_spec in sorted_modules:
            # Find coding tasks for this module's dependencies (used as context)
            dep_tasks = [
                t for t in code_tasks
                if any(dep in t.description for dep in module_spec.dependencies)
            ]

            # ---- Coding task for this module ----
            methods_desc = "\n".join(
                f"  - {m.name}{m.parameters}: {m.description}"
                for m in module_spec.methods
            )

            dep_list = ', '.join(module_spec.dependencies) or 'None'
            shared = f"\nShared types/constants:\n{design.shared_types}" if design.shared_types else ""
            integration = f"\nIntegration notes: {design.integration_notes}" if design.integration_notes else ""

            code_task = Task(
                description=f"""Implement the Python module '{module_spec.module_name}' \
with class '{module_spec.class_name}'.

Module purpose: {module_spec.description}

Requirements context:
{refined_requirements}

Methods to implement:
{methods_desc}

Dependencies on other modules: {dep_list}
{shared}
{integration}

The module must be completely self-contained and importable.
If this module depends on other modules, import them by name (e.g., 'from inventory import Inventory').""",
                expected_output=f"""A complete Python module '{module_spec.module_name}' implementing '{module_spec.class_name}'.
IMPORTANT: Output ONLY the raw Python code without any markdown formatting, code block delimiters, or backticks.
The output should be valid Python code that can be directly saved to a file and executed.""",
                agent=be_agent,
                context=dep_tasks if dep_tasks else None,
                output_file=f'output/{module_spec.module_name}',
            )
            all_tasks.append(code_task)
            code_tasks.append(code_task)

            # ---- Test task for this module ----
            module_import = module_spec.module_name.replace('.py', '')
            test_task = Task(
                description=f"""Write comprehensive unit tests for the module '{module_spec.module_name}'.
Test the class '{module_spec.class_name}' and all its public methods.

Include tests for:
- Happy path / normal operation
- Edge cases and boundary conditions
- Error handling and invalid inputs
- Integration with dependencies if any: {dep_list}

Import the module as: from {module_import} import {module_spec.class_name}""",
                expected_output=f"""A test module 'test_{module_spec.module_name}' with comprehensive unit tests.
IMPORTANT: Output ONLY the raw Python code without any markdown formatting, code block delimiters, or backticks.
The output should be valid Python code that can be directly saved to a file and executed.""",
                agent=qa_agent,
                context=[code_task],
                output_file=f'output/test_{module_spec.module_name}',
            )
            all_tasks.append(test_task)

        # ---- Frontend integration task ----
        module_list = ", ".join(m.module_name for m in design.modules)
        class_imports = "\n".join(
            f"from {m.module_name.replace('.py', '')} import {m.class_name}"
            for m in design.modules
        )

        frontend_task = Task(
            description=f"""Write a Gradio UI in module 'app.py' that demonstrates the entire \
{design.system_name} system.

The system consists of these modules: {module_list}

Import the classes like this:
{class_imports}

The UI should:
- Provide a unified interface that integrates all modules
- Have a tab or section for each module's functionality
- Be a simple prototype/demo (assume 1 user)
- Be in the same directory as the backend modules
- Handle errors gracefully with user-friendly messages

Integration notes: {design.integration_notes}""",
            expected_output="""A Gradio UI in module app.py that demonstrates all backend modules.
IMPORTANT: Output ONLY the raw Python code without any markdown formatting, code block delimiters, or backticks.
The output should be valid Python code that can be directly saved to a file and executed.""",
            agent=fe_agent,
            context=code_tasks,
            output_file='output/app.py',
        )
        all_tasks.append(frontend_task)

        return Crew(
            agents=[be_agent, qa_agent, fe_agent],
            tasks=all_tasks,
            process=Process.sequential,
            verbose=True,
        )

    @staticmethod
    def _topological_sort(modules: List[ModuleSpec]) -> List[ModuleSpec]:
        """Sort modules so that dependencies come before dependents."""
        name_to_module = {m.module_name: m for m in modules}
        visited: set = set()
        result: List[ModuleSpec] = []

        def visit(mod: ModuleSpec):
            if mod.module_name in visited:
                return
            visited.add(mod.module_name)
            for dep_name in mod.dependencies:
                if dep_name in name_to_module:
                    visit(name_to_module[dep_name])
            result.append(mod)

        for m in modules:
            visit(m)
        return result
