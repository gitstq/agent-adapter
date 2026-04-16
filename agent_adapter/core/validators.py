"""Schema validators for output formats."""

from typing import Any


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


def validate_output(data: dict[str, Any], target_format: str) -> None:
    """Validate that converted output meets minimum requirements."""
    issues = []

    # Must have some content
    if not data:
        issues.append("Output is empty")

    # Must not be all metadata
    content_keys = [k for k in data.keys() if not k.startswith("_agent_adapter")]
    if not content_keys:
        issues.append("Output contains only metadata, no agent content")

    # Format-specific checks
    if target_format == "claude_code":
        if "instructions" not in data and "description" not in data:
            issues.append("Claude Code format requires 'instructions' or 'description' field")
    elif target_format == "langchain":
        if not data.get("name") and not data.get("prompt"):
            issues.append("LangChain format requires 'name' or 'prompt' field")
    elif target_format == "crewai":
        if "agents" not in data:
            issues.append("CrewAI format requires 'agents' field")
    elif target_format == "openai_agents":
        if not data.get("name") and not data.get("instructions"):
            issues.append("OpenAI Agents format requires 'name' or 'instructions' field")
    elif target_format == "autogen":
        if "agents" not in data:
            issues.append("AutoGen format requires 'agents' field")

    if issues:
        raise ValidationError(f"Validation failed: {'; '.join(issues)}")


def validate_input_schema(data: dict[str, Any], source_format: str) -> bool:
    """Validate input data against expected schema."""
    if not isinstance(data, dict):
        raise ValidationError("Input must be a JSON/YAML/TOML object, not a list or primitive")

    if source_format == "claude_code":
        return True  # Very permissive
    elif source_format == "langchain":
        return "name" in data or "prompt" in data or "tools" in data
    elif source_format == "crewai":
        return "agents" in data or "tasks" in data
    elif source_format == "openai_agents":
        return True
    elif source_format == "autogen":
        return True

    return True
