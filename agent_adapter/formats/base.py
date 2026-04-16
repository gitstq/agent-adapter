"""Base format class and shared data models."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class FormatMetadata:
    """Metadata describing an agent format."""
    name: str
    display_name: str
    description: str
    file_extensions: list[str]
    website_url: Optional[str] = None
    version: str = "1.0"


@dataclass
class ToolDefinition:
    """Normalized tool definition."""
    name: str
    description: str
    parameters: dict[str, Any] = field(default_factory=dict)
    type: str = "function"


@dataclass
class MemoryDefinition:
    """Normalized memory/buffer definition."""
    type: str  # buffer, vector, summary
    config: dict[str, Any] = field(default_factory=dict)


@dataclass
class IntermediateAgent:
    """Framework-agnostic intermediate representation of an agent."""
    name: str
    description: str
    instructions: str
    tools: list[ToolDefinition] = field(default_factory=list)
    memory: Optional[MemoryDefinition] = None
    llm_config: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseAgentFormat(ABC):
    """Abstract base class for all agent format converters."""

    @abstractmethod
    def metadata(self) -> FormatMetadata:
        """Return format metadata."""
        pass

    @abstractmethod
    def normalize(self, raw: dict[str, Any]) -> IntermediateAgent:
        """Parse a raw format dict into intermediate representation."""
        pass

    @abstractmethod
    def from_intermediate(self, intermediate: IntermediateAgent) -> dict[str, Any]:
        """Convert intermediate representation into this format's dict."""
        pass

    def validate(self, data: dict[str, Any]) -> bool:
        """Optional format-specific validation. Return True if valid."""
        return True

    def _safe_get(self, data: dict[str, Any], *keys: str, default: Any = None) -> Any:
        """Safely navigate nested dict keys."""
        result = data
        for key in keys:
            if isinstance(result, dict):
                result = result.get(key, default)
            else:
                return default
        return result
