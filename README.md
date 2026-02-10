# Engineering Team Crew

**A multi-agent software engineering team that autonomously designs, builds, tests, and ships complete Python applications from a natural-language requirements spec.**

Give it a product idea. Five specialized AI agents collaborate through a two-phase pipeline to produce a working codebase: refined requirements, modular architecture, backend modules, unit tests, and a Gradio UI -- all generated end-to-end without human intervention.

---

## High-Level Overview

### The Problem

Building a multi-module Python application from scratch requires multiple cognitive modes: requirements analysis, system design, implementation, testing, and frontend integration. Traditional LLM code generation treats this as a single monolithic prompt, producing shallow, unstructured output that falls apart at module boundaries.

### Why an Agentic Approach

This system decomposes the software engineering process into **five specialized roles** with distinct goals, backstories, and tool access. Each agent reasons within its domain, producing typed artifacts that flow to the next agent. The architecture mirrors how a real engineering team operates:

1. A **Business Analyst** refines vague requirements into precise specifications
2. An **Engineering Lead** decomposes the system into modules with typed interfaces
3. **Backend Engineers** implement each module independently
4. **QA Engineers** write comprehensive tests for each module
5. A **Frontend Engineer** integrates everything into a unified UI

### What Makes This Different

- **Two-phase execution**: Phase 1 (analysis + design) produces a structured `DesignOutput` schema. Phase 2 dynamically creates N coding tasks + N test tasks + 1 frontend task based on that schema. The task graph is not hardcoded -- it adapts to the design.
- **Pydantic-enforced contracts**: The engineering lead's output is validated against a strict schema (`DesignOutput`, `ModuleSpec`, `MethodSpec`). If the LLM hallucinates a malformed design, Pydantic rejects it before any code is written.
- **Topological dependency resolution**: Modules are sorted by their dependency graph before implementation, so a module that imports from another module is always built after its dependency.
- **Safe code execution**: Backend engineers and QA engineers run code inside a sandboxed Docker container via crewAI's Code Interpreter tool, with a custom Debian-based Dockerfile that avoids Alpine SSL/pip failures.

---

## Key Features

| Feature | Description |
|---|---|
| **Autonomous goal decomposition** | Natural-language requirements are decomposed into a structured module graph without human prompting |
| **Dynamic task generation** | The number of coding/testing tasks is determined at runtime by the engineering lead's design output |
| **Typed inter-agent contracts** | Pydantic models (`DesignOutput`, `RefinedRequirements`) enforce structure between phases |
| **Sandboxed code execution** | Backend and QA agents execute code in isolated Docker containers |
| **Multi-model orchestration** | GPT-4o for planning/design (high reasoning), GPT-4o-mini for implementation (high throughput) |
| **Dependency-aware build order** | Topological sort ensures modules are built after their dependencies |
| **Full test generation** | Every backend module gets a companion test suite covering happy paths, edge cases, and error handling |
| **Gradio UI generation** | A frontend agent produces a unified demo application that integrates all backend modules |

---

## Agent Architecture

```
                    requirements (natural language)
                              |
                    +---------v----------+
                    |  PHASE 1 (Static)  |
                    +--------------------+
                              |
              +---------------+----------------+
              |                                |
    +---------v-----------+     +--------------v--------------+
    |   Business Analyst  |     |      Engineering Lead       |
    |      (GPT-4o)       |---->|          (GPT-4o)           |
    |                     |     |                             |
    | Refines reqs, finds |     | Designs module graph with   |
    | edge cases, NFRs,   |     | classes, methods, deps.     |
    | assumptions         |     | Output: DesignOutput schema |
    +---------------------+     +-----------------------------+
                                          |
                                  DesignOutput (Pydantic)
                                          |
                    +---------------------v---------------------+
                    |           PHASE 2 (Dynamic)               |
                    |  N modules -> N code tasks + N test tasks  |
                    +-------------------------------------------+
                              |
        +---------------------+---------------------+
        |                     |                     |
  +-----v-------+      +-----v-------+      +------v------+
  |   Backend    | x N  |     QA      | x N  |  Frontend   | x 1
  |   Engineer   |      |   Engineer  |      |  Engineer   |
  | (GPT-4o-mini)|      | (GPT-4o-mini)|     | (GPT-4o-mini)|
  |              |      |             |      |             |
  | Implements   |      | Writes unit |      | Builds      |
  | each module  |      | tests per   |      | Gradio UI   |
  | in order     |      | module      |      | integrating |
  +--------------+      +-------------+      | all modules |
                                             +-------------+
                              |
                    +---------v----------+
                    |      output/       |
                    | module_1.py        |
                    | test_module_1.py   |
                    | ...                |
                    | app.py             |
                    | system_design.json |
                    +--------------------+
```

### Component Breakdown

| Component | Role | Description |
|---|---|---|
| **Business Analyst** | Planner | Refines raw requirements into structured specs. Identifies edge cases, non-functional requirements, ambiguities, and assumptions. |
| **Engineering Lead** | Architect | Decomposes the system into modules with typed interfaces. Produces a `DesignOutput` schema with `ModuleSpec` entries defining classes, methods, and dependencies. |
| **Backend Engineer** | Executor | Implements each module as self-contained Python code. Runs in sandboxed Docker for safe code execution. Receives dependency context from previously built modules. |
| **QA Engineer** | Validator | Writes comprehensive unit tests for each module. Covers happy paths, edge cases, error handling, and integration points. Also runs in sandboxed Docker. |
| **Frontend Engineer** | Integrator | Produces a Gradio `app.py` that imports all backend modules and exposes their functionality through a tabbed UI. |
| **Crew Controller** | Orchestrator | `crew.py` manages both phases: static YAML-configured Phase 1, then programmatically built Phase 2 with topological sorting and dynamic task injection. |
| **Pydantic Models** | Contract Layer | `models.py` defines `DesignOutput`, `ModuleSpec`, `MethodSpec`, and `RefinedRequirements` -- the typed contracts between phases. |
| **Code Interpreter Patch** | Tool Adapter | `code_interpreter_patch.py` monkey-patches crewAI's Code Interpreter to use a custom Debian Dockerfile and make `libraries_used` optional. |

---

## Agent Loop (Core Logic)

```
1. RECEIVE GOAL
   User provides natural-language requirements in main.py

2. PHASE 1: PLAN
   a. Business Analyst analyzes requirements
      -> Output: RefinedRequirements (Pydantic)
   b. Engineering Lead designs the system
      -> Output: DesignOutput (Pydantic) with N ModuleSpecs

3. VALIDATE DESIGN
   Pydantic validates the DesignOutput schema.
   If validation fails, the LLM retries.

4. GENERATE TASK GRAPH
   crew.py reads DesignOutput.modules, topologically sorts
   by dependencies, and creates:
     - N coding tasks (one per module, in dependency order)
     - N testing tasks (one per module, depends on its code task)
     - 1 frontend task (depends on all coding tasks)

5. PHASE 2: EXECUTE
   Sequential execution of 2N+1 tasks.
   Each agent receives context from upstream tasks.

6. WRITE OUTPUT
   Each task writes its output to output/ as a .py file.

7. TERMINATE
   All files written. System prints summary and exits.
```

There is no reflection/retry loop at the crew level -- each agent operates in a single pass. crewAI handles per-agent retries (up to `max_retry_limit=3`) for tool execution failures.

---

## Tools & Capabilities

### Available Tools

| Tool | Used By | Description |
|---|---|---|
| **Code Interpreter** | Backend Engineer, QA Engineer | Executes Python code inside a sandboxed Docker container. Used for validating implementations and running tests during generation. |

### Tool Selection Strategy

Tools are assigned at the agent level via `allow_code_execution=True` in `crew.py`. Only the Backend Engineer and QA Engineer have code execution access. The Business Analyst, Engineering Lead, and Frontend Engineer operate without tools -- they are pure reasoning agents.

### Constraints & Guardrails

- Code execution runs in Docker (`python:3.12-slim`) with a 500-second timeout per execution
- Maximum 3 retries per tool invocation
- The `libraries_used` parameter is patched to be optional (some LLMs omit it)
- A custom Dockerfile replaces crewAI's default Alpine image to avoid SSL/pip build failures

### Failure Handling

- If the Code Interpreter Docker container fails to build, the patch falls back to `user_dockerfile_path=None` (crewAI default)
- If an agent's tool call fails after 3 retries, the task proceeds with the last available output
- If Phase 1 fails to produce a valid `DesignOutput`, the system prints a diagnostic and exits before Phase 2

---

## Memory Design

### Short-Term Memory (Context Window)

Each agent operates within its LLM's context window. Inter-task context is passed via crewAI's `context` parameter:

- **Coding tasks** receive context from their dependency tasks (modules they import from)
- **Test tasks** receive context from their corresponding coding task
- **Frontend task** receives context from all coding tasks

### Long-Term Memory

This system does not use persistent long-term memory (no vector DB, no file-based memory store). Each run is stateless. However:

- `output/system_design.json` persists the engineering lead's design output for debugging
- All generated `.py` files are written to `output/` and persist across runs

### What Gets Stored

| Artifact | Location | Purpose |
|---|---|---|
| System design | `output/system_design.json` | Structured design output from Phase 1 |
| Backend modules | `output/<module_name>.py` | Generated implementation code |
| Test suites | `output/test_<module_name>.py` | Generated unit tests |
| Frontend app | `output/app.py` | Generated Gradio UI |

### Privacy Considerations

- No user data is stored beyond the current session
- API keys are loaded from `.env` and never written to output files
- Code execution happens in ephemeral Docker containers that are destroyed after each run

---

## Models Used

| Model | Role | Phase | Why |
|---|---|---|---|
| **GPT-4o** | Business Analyst, Engineering Lead | Phase 1 | High reasoning capability needed for requirements analysis and system architecture. These tasks require nuanced understanding of software design patterns and edge cases. |
| **GPT-4o-mini** | Backend Engineer, Frontend Engineer, QA Engineer | Phase 2 | High throughput for code generation. Implementation tasks are more constrained (specific module spec + method signatures), so a smaller model with lower latency and cost is sufficient. |

### Model Configuration

Models are configured per-agent in `config/agents.yaml`. To switch models (e.g., to Claude Sonnet), edit the `llm` field:

```yaml
backend_engineer:
  llm: gpt-4o-mini          # change to anthropic/claude-sonnet-4-20250514
```

No embedding models or vision/speech models are used.

---

## Installation

### System Requirements

- Python 3.10 - 3.12
- Docker (for Code Interpreter sandboxed execution)
- [`uv`](https://github.com/astral-sh/uv) package manager (recommended) or `pip`

### Setup

```bash
# Clone and navigate
cd engineering_team

# Install dependencies
uv sync

# Or with pip
pip install -e .

# Create .env with your API keys
cp .env.example .env
# Edit .env and add:
#   OPENAI_API_KEY=sk-...
#   ANTHROPIC_API_KEY=sk-ant-...  (if using Claude models)
```

### Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | Yes (if using GPT models) | OpenAI API key |
| `ANTHROPIC_API_KEY` | Yes (if using Claude models) | Anthropic API key |

---

## Usage

### Basic Usage

```bash
# Run the full two-phase pipeline
uv run engineering_team

# Or directly
python -m engineering_team.main
```

This will:
1. Run Phase 1 (requirements analysis + system design)
2. Print the design summary
3. Run Phase 2 (dynamic implementation + testing + frontend)
4. Write all output files to `output/`

### Changing the Product

Edit the `requirements` string in `src/engineering_team/main.py`:

```python
requirements = """
Build a task management system with...
"""
```

The agents will autonomously design and build whatever system the requirements describe.

### Running the Generated App

After the crew finishes:

```bash
cd output
python app.py
# Opens Gradio UI at http://127.0.0.1:7860
```

### Example Products Built

| Product | Modules | Description |
|---|---|---|
| Online Bookstore | 4 | Inventory, accounts, catalog, order management |
| Autonomous SDR Studio | 5 | Signal processing, modulation, spectrum analysis, recording, playback |
| Autonomous Product Manager | 6 | Feedback analysis, metrics interpretation, prioritization, roadmap generation, PRD generation, audit logging |

---

## Configuration

### Agent Parameters

Configured in `config/agents.yaml`:

| Parameter | Default | Description |
|---|---|---|
| `llm` | Per-agent (see Models) | LLM model identifier |
| `allow_code_execution` | `true` for BE/QA | Enables Docker sandboxed code execution |
| `code_execution_mode` | `safe` | `safe` (Docker) or `unsafe` (local) |
| `max_execution_time` | `500` | Seconds before code execution timeout |
| `max_retry_limit` | `3` | Max retries per failed tool invocation |

### Task Configuration

Phase 1 tasks are configured in `config/tasks.yaml`. Phase 2 tasks are generated programmatically in `crew.py` based on the design output. Key parameters:

| Parameter | Description |
|---|---|
| `output_pydantic` | Forces structured Pydantic output (Phase 1 tasks) |
| `output_file` | File path where task output is written |
| `context` | List of upstream tasks whose outputs are passed as context |

### Process Mode

Both phases use `Process.sequential` -- tasks execute one at a time in dependency order. crewAI also supports `Process.hierarchical` (a manager agent delegates), but sequential is more predictable for code generation.

---

## Evaluation & Metrics

### How Agent Performance Is Measured

This project does not include automated benchmarks. Quality is evaluated manually:

- **Structural correctness**: Do all generated modules parse as valid Python? (`py_compile`)
- **Import correctness**: Do modules import each other correctly based on the dependency graph?
- **Test pass rate**: Do the generated tests pass when run against the generated code?
- **UI functionality**: Does the Gradio app launch and demonstrate all backend modules?

### Known Limitations

| Limitation | Description |
|---|---|
| **Stub output quality** | LLMs (especially mini models) may produce placeholder implementations rather than production logic. Manual refinement is often needed. |
| **Single-pass generation** | There is no reflection loop -- agents do not self-evaluate or rewrite their output. |
| **No cross-module integration testing** | Each module is tested in isolation. Integration tests across modules are not generated. |
| **Context window limits** | For large systems (10+ modules), later tasks may lose context from early modules. |
| **Non-deterministic** | LLM outputs vary between runs even with identical inputs. |

---

## Safety & Guardrails

### Prompt Constraints

- Each agent has a focused `role`, `goal`, and `backstory` that constrain its behavior to its specialization
- The engineering lead's output is validated against a Pydantic schema before any code is generated
- Task descriptions include explicit formatting instructions ("Output ONLY raw Python code without markdown")

### Tool Access Limits

- Only Backend Engineer and QA Engineer have code execution access
- Code execution is sandboxed in Docker (not on the host machine)
- Execution timeout: 500 seconds per invocation
- Retry limit: 3 attempts per tool call

### Cost Controls

- Phase 1 (expensive GPT-4o reasoning) is limited to exactly 2 tasks
- Phase 2 (cheaper GPT-4o-mini) handles the N*2+1 implementation tasks
- No recursive agent calls or unbounded loops

### Failure Modes

| Failure | Mitigation |
|---|---|
| Phase 1 produces invalid design | Pydantic validation rejects it; system exits with diagnostic |
| Code Interpreter Docker build fails | Falls back to crewAI default image |
| Agent produces malformed code | Task output is written as-is; manual review needed |
| API rate limiting | crewAI handles backoff/retry internally |
| Context window exceeded | Later tasks may receive truncated context; reduce module count |

---

## Ethics & Responsible Use

### Intended Use Cases

- Rapid prototyping of multi-module Python applications
- Exploring system design options before manual implementation
- Educational tool for understanding multi-agent orchestration
- Generating scaffolding and test suites for new projects

### Prohibited Uses

- Generating production systems without human review
- Automated code deployment without testing
- Generating code that interacts with real user data without security review

### Transparency

- All agent reasoning is logged to stdout via `verbose=True`
- The system design is persisted as JSON for human inspection
- Every generated file is written as readable Python (not compiled/obfuscated)

---

## Project Structure

```
engineering_team/
|
+-- src/engineering_team/          # Core agent orchestration
|   +-- main.py                    # Entry point: requirements + two-phase execution
|   +-- crew.py                    # Agent/task definitions, dynamic task creation
|   +-- models.py                  # Pydantic schemas (DesignOutput, ModuleSpec, etc.)
|   +-- code_interpreter_patch.py  # Monkey-patches crewAI for Docker + optional fields
|   +-- config/
|   |   +-- agents.yaml            # Agent definitions (role, goal, backstory, llm)
|   |   +-- tasks.yaml             # Phase 1 task definitions
|   +-- tools/
|       +-- custom_tool.py         # Custom tool definitions (extensible)
|
+-- docker/
|   +-- Dockerfile                 # Debian-based Python 3.12 image for Code Interpreter
|
+-- output/                        # Generated code (created at runtime)
|   +-- feedback_analyzer.py       # Example: generated backend module
|   +-- test_feedback_analyzer.py  # Example: generated test suite
|   +-- app.py                     # Example: generated Gradio UI
|   +-- system_design.json         # Persisted design output from Phase 1
|
+-- pyproject.toml                 # Project metadata and dependencies
+-- .env                           # API keys (not committed)
+-- README.md
```

---

## Roadmap

### Planned Features

- [ ] **Reflection loop**: Add a critic agent that reviews generated code and requests rewrites for quality issues
- [ ] **Parallel execution**: Run independent module implementations concurrently (crewAI `Process.hierarchical`)
- [ ] **Integration test generation**: Generate cross-module integration tests after all modules are built
- [ ] **Memory persistence**: Store successful designs in a vector DB for retrieval-augmented generation on similar requirements
- [ ] **Cost tracking**: Log token usage and estimated cost per phase/agent
- [ ] **Streaming output**: Stream agent reasoning to a web UI instead of stdout

### Known Gaps

- No automated quality gate between Phase 1 and Phase 2
- No support for incremental builds (changing one module requires regenerating all)
- Generated Gradio UIs are functional but not production-polished
- No support for non-Python targets (TypeScript, Go, etc.)

---

## Contributing

### How to Contribute

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. Run syntax validation: `python -m py_compile src/engineering_team/crew.py`
5. Submit a pull request

### Coding Standards

- Python 3.10+ type hints throughout
- Pydantic v2 for all data models
- YAML for agent/task configuration (no hardcoded prompts in Python)
- Descriptive commit messages

### Issue & PR Process

- Use GitHub Issues for bugs and feature requests
- PRs should reference the issue they address
- Include a brief description of what changed and why

---

## License

MIT License. See `LICENSE` for details.

### Third-Party Licenses

- [crewAI](https://github.com/crewAIInc/crewAI) -- MIT License
- [Gradio](https://github.com/gradio-app/gradio) -- Apache 2.0
- [Pydantic](https://github.com/pydantic/pydantic) -- MIT License

---

## Citation

If you use this project in research or writing:

```bibtex
@software{engineering_team_crew,
  title   = {Engineering Team Crew: Multi-Agent Software Engineering with crewAI},
  year    = {2025},
  url     = {https://github.com/your-org/engineering-team-crew},
  note    = {A two-phase multi-agent system that autonomously designs, builds, tests,
             and ships Python applications from natural-language requirements.}
}
```

### Inspiration

- [crewAI framework](https://github.com/crewAIInc/crewAI) -- Multi-agent orchestration
- [AutoGPT](https://github.com/Significant-Gravitas/AutoGPT) -- Autonomous agent architecture patterns
- [MetaGPT](https://github.com/geekan/MetaGPT) -- Software engineering agent team concept

---

## Acknowledgments

- **crewAI** -- Agent orchestration framework that powers the multi-agent pipeline
- **OpenAI / Anthropic** -- LLM providers for agent reasoning and code generation
- **Gradio** -- UI framework used both as a generation target and for the demo application
- **Pydantic** -- Schema validation layer that enforces typed contracts between agent phases
