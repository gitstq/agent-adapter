"""Universal agent definition format converter engine."""

from __future__ import annotations

import json
import yaml
import toml
from pathlib import Path
from typing import Any, Optional

from pydantic import BaseModel, Field

from agent_adapter.formats.base import BaseAgentFormat, FormatMetadata
from agent_adapter.formats.claude_code import ClaudeCodeFormat
from agent_adapter.formats.langchain import LangChainFormat
from agent_adapter.formats.crewai import CrewAIFormat
from agent_adapter.formats.openai_agents import OpenAIAgentsFormat
from agent_adapter.formats.autogen import AutoGenFormat
from agent_adapter.core.validators import validate_output


class ConversionOptions(BaseModel):
    """Options controlling conversion behavior."""
    preserve_comments: bool = True
    indent: int = 2
    add_metadata: bool = True
    warn_on_loss: bool = True
    output_format: Optional[str] = None  # auto-detect from target


class Converter:
    """Main conversion engine supporting multiple agent framework formats."""

    # Registry of all supported formats
    FORMAT_REGISTRY: dict[str, type[BaseAgentFormat]] = {
        "claude_code": ClaudeCodeFormat,
        "langchain": LangChainFormat,
        "crewai": CrewAIFormat,
        "openai_agents": OpenAIAgentsFormat,
        "autogen": AutoGenFormat,
    }

    @classmethod
    def detect_format(cls, data: dict[str, Any]) -> str:
        """Auto-detect the source format from data structure."""
        # Claude Code: has "instructions", "tools", "tool_roles", "allowed_tool_paths"
        if ("instructions" in data or "tool_roles" in data) and "model" not in data:
            return "claude_code"
        # LangChain: has "llm", "tools", "memory", "chain"
        if "llm" in data and ("tools" in data or "chain" in data):
            return "langchain"
        # CrewAI: has "agents", "tasks", "process"
        if "agents" in data and "tasks" in data and "process" in data:
            return "crewai"
        # OpenAI Agents SDK: has "instructions", "tools" (list of tool dicts)
        if "model" in data or ("instructions" in data and isinstance(data.get("tools"), list) and "model" not in data):
            return "openai_agents"
        # AutoGen: has "config_list", "llm_config"
        if "config_list" in data or "llm_config" in data:
            return "autogen"
        return "unknown"

    @classmethod
    def detect_format_from_file(cls, file_path: str | Path) -> tuple[dict[str, Any], str]:
        """Load a file and detect its format."""
        path = Path(file_path)
        ext = path.suffix.lower()

        if ext in (".yaml", ".yml"):
            with open(path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
        elif ext == ".toml":
            with open(path, encoding="utf-8") as f:
                data = toml.load(f)
        elif ext == ".json":
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        else:
            # Try JSON first, then YAML
            with open(path, encoding="utf-8") as f:
                content = f.read()
            try:
                data = json.loads(content)
            except json.JSONDecodeError:
                data = yaml.safe_load(content)

        fmt = cls.detect_format(data)
        return data, fmt

    @classmethod
    def convert(
        cls,
        data: dict[str, Any],
        source_format: str,
        target_format: str,
        options: Optional[ConversionOptions] = None,
    ) -> dict[str, Any]:
        """Convert agent definition from source to target format."""
        if options is None:
            options = ConversionOptions()

        if source_format == target_format:
            return data

        if source_format not in cls.FORMAT_REGISTRY:
            raise ValueError(f"Unsupported source format: {source_format}")
        if target_format not in cls.FORMAT_REGISTRY:
            raise ValueError(f"Unsupported target format: {target_format}")

        source_cls = cls.FORMAT_REGISTRY[source_format]
        target_cls = cls.FORMAT_REGISTRY[target_format]

        # Parse source
        source_instance = source_cls()
        normalized = source_instance.normalize(data)

        # Convert to intermediate representation
        # Convert to target
        target_instance = target_cls()
        result = target_instance.from_intermediate(normalized)

        # Validate
        validate_output(result, target_format)

        # Add metadata
        if options.add_metadata:
            result = cls._add_metadata(result, source_format, target_format, options)

        return result

    @classmethod
    def _add_metadata(
        cls,
        data: dict[str, Any],
        source_format: str,
        target_format: str,
        options: ConversionOptions,
    ) -> dict[str, Any]:
        """Add conversion metadata as a top-level comment field."""
        metadata = {
            "_agent_adapter_meta": {
                "converted_from": source_format,
                "converted_to": target_format,
                "version": "1.0.0",
            }
        }
        return {**metadata, **data}

    @classmethod
    def supported_formats(cls) -> list[str]:
        """List all supported format names."""
        return list(cls.FORMAT_REGISTRY.keys())

    @classmethod
    def format_info(cls, fmt: str) -> FormatMetadata:
        """Get metadata about a specific format."""
        if fmt not in cls.FORMAT_REGISTRY:
            raise ValueError(f"Unknown format: {fmt}")
        instance = cls.FORMAT_REGISTRY[fmt]()
        return instance.metadata()

    @classmethod
    def convert_file(
        cls,
        input_path: str | Path,
        output_path: str | Path,
        source_format: Optional[str] = None,
        target_format: str = "claude_code",
        options: Optional[ConversionOptions] = None,
    ) -> None:
        """Convert a file from source to target format."""
        data, detected = cls.detect_format_from_file(input_path)
        source = source_format or detected

        if source == "unknown":
            raise ValueError(
                f"Cannot auto-detect source format for {input_path}. "
                "Please specify --from explicitly."
            )

        result = cls.convert(data, source, target_format, options)

        # Determine output format
        out_path = Path(output_path)
        ext = out_path.suffix.lower()
        if ext == ".toml":
            with open(out_path, "w", encoding="utf-8") as f:
                toml.dump(result, f)
        elif ext in (".yaml", ".yml"):
            with open(out_path, "w", encoding="utf-8") as f:
                yaml.dump(result, f, allow_unicode=True, default_flow_style=False, indent=options.indent if options else 2)
        else:
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=options.indent if options else 2)

    @classmethod
    def convert_directory(
        cls,
        input_dir: str | Path,
        output_dir: str | Path,
        source_format: Optional[str],
        target_format: str = "claude_code",
        pattern: str = "*.json",
        options: Optional[ConversionOptions] = None,
    ) -> dict[str, str]:
        """Batch convert files in a directory."""
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        results = {}
        for file_path in input_path.glob(pattern):
            try:
                rel = file_path.relative_to(input_path)
                out_file = output_path / rel
                out_file.parent.mkdir(parents=True, exist_ok=True)
                cls.convert_file(file_path, out_file, source_format, target_format, options)
                results[str(file_path)] = "success"
            except Exception as e:
                results[str(file_path)] = f"error: {e}"

        return results
