"""
Monkey-patch to fix Code Interpreter tool:
1. Make libraries_used optional (some LLMs omit it)
2. Use custom Dockerfile - default Alpine image fails on pip install during build
"""
import os

from crewai_tools.tools.code_interpreter_tool.code_interpreter_tool import (
    CodeInterpreterTool,
)
from pydantic import BaseModel, Field
from typing import List

# Path to custom Dockerfile directory (Debian-based, avoids Alpine pip/SSL failures)
# Docker build API expects a directory containing a file named "Dockerfile"
_PATCH_DIR = os.path.dirname(os.path.abspath(__file__))
_CUSTOM_DOCKERFILE_DIR = os.path.join(
    _PATCH_DIR, "..", "..", "docker"
)
_CUSTOM_DOCKERFILE_DIR = os.path.abspath(_CUSTOM_DOCKERFILE_DIR)

# Create patched schema with optional libraries_used (default: empty list)
class PatchedCodeInterpreterSchema(BaseModel):
    """Input for CodeInterpreterTool - patched to make libraries_used optional."""

    code: str = Field(
        ...,
        description="Python3 code used to be interpreted in the Docker container. ALWAYS PRINT the final result and the output of the code",
    )
    libraries_used: List[str] = Field(
        default_factory=list,
        description="List of libraries used in the code with proper installing names. Example: numpy,pandas,beautifulsoup4. Use [] if no external libraries needed.",
    )


# Patch the CodeInterpreterTool to use our schema
CodeInterpreterTool.args_schema = PatchedCodeInterpreterSchema  # type: ignore

# Patch crewai Agent to use custom Dockerfile when creating Code Interpreter
def _patched_get_code_execution_tools(self):
    try:
        from crewai_tools import CodeInterpreterTool

        unsafe_mode = self.code_execution_mode == "unsafe"
        return [
            CodeInterpreterTool(
                unsafe_mode=unsafe_mode,
                user_dockerfile_path=_CUSTOM_DOCKERFILE_DIR
                if os.path.isdir(_CUSTOM_DOCKERFILE_DIR)
                else None,
            )
        ]
    except ModuleNotFoundError:
        self._logger.log(
            "info", "Coding tools not available. Install crewai_tools. "
        )
        return []


# Apply patch to crewai Agent
from crewai.agent import Agent

Agent.get_code_execution_tools = _patched_get_code_execution_tools  # type: ignore
