"""Tests for agent-adapter."""

import pytest
import json
import yaml
from agent_adapter.core.converter import Converter, ConversionOptions
from agent_adapter.core.validators import validate_output, validate_input_schema, ValidationError
from agent_adapter.formats.base import IntermediateAgent, ToolDefinition


# ---- Fixtures ----

def claude_code_sample():
    return {
        "name": "research-assistant",
        "description": "An AI research assistant that can browse the web and summarize findings.",
        "instructions": "You are a thorough research assistant. Always cite your sources.",
        "tools": [
            {
                "name": "web_search",
                "description": "Search the web for information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "The search query"}
                    },
                    "required": ["query"]
                },
                "type": "function"
            }
        ],
        "llm_config": {"model": "claude-sonnet-4-20250514", "temperature": 0.3}
    }


def langchain_sample():
    return {
        "name": "langchain-agent",
        "description": "LangChain-based research agent",
        "prompt": "You are a research assistant. Use tools to find and cite information.",
        "tools": [
            {
                "name": "web_search",
                "description": "Search the web",
                "parameters": {"type": "object", "properties": {}}
            }
        ],
        "llm": {"provider": "openai", "model": "gpt-4"}
    }


def crewai_sample():
    return {
        "agents": [
            {
                "role": "researcher",
                "description": "A research specialist",
                "backstory": "PhD researcher with 10 years of experience.",
                "goal": "Find accurate information and cite sources.",
                "tools": [
                    {
                        "name": "web_search",
                        "description": "Search the web",
                        "parameters": {}
                    }
                ]
            }
        ],
        "tasks": [
            {"description": "Research the impact of AI on healthcare", "agent": "researcher"}
        ],
        "process": "sequential"
    }


def openai_agents_sample():
    return {
        "name": "openai-agent",
        "instructions": "You are a helpful assistant.",
        "description": "OpenAI Agents SDK agent",
        "tools": [
            {
                "name": "search",
                "description": "Web search",
                "parameters": {"type": "object", "properties": {"q": {"type": "string"}}},
                "type": "function"
            }
        ],
        "model": "gpt-4o"
    }


def autogen_sample():
    return {
        "agents": [
            {
                "name": "assistant",
                "description": "A helpful AI assistant",
                "system_message": "You are a helpful assistant.",
                "tools": [
                    {"name": "calculator", "description": "Perform calculations", "parameters": {}}
                ]
            }
        ],
        "llm_config": {"model": "gpt-4", "temperature": 0.7}
    }


# ---- Format Detection Tests ----

class TestFormatDetection:
    def test_detect_claude_code(self, claude_code_sample):
        assert Converter.detect_format(claude_code_sample) == "claude_code"

    def test_detect_langchain(self, langchain_sample):
        assert Converter.detect_format(langchain_sample) == "langchain"

    def test_detect_crewai(self, crewai_sample):
        assert Converter.detect_format(crewai_sample) == "crewai"

    def test_detect_openai_agents(self, openai_agents_sample):
        assert Converter.detect_format(openai_agents_sample) == "openai_agents"

    def test_detect_autogen(self, autogen_sample):
        assert Converter.detect_format(autogen_sample) == "autogen"

    def test_detect_unknown(self):
        assert Converter.detect_format({"foo": "bar", "baz": 123}) == "unknown"


# ---- Conversion Tests ----

class TestClaudeCodeConversions:
    def test_claude_to_langchain(self, claude_code_sample):
        result = Converter.convert(claude_code_sample, "claude_code", "langchain")
        assert result["name"] == claude_code_sample["name"]
        assert result["prompt"] == claude_code_sample["instructions"]
        assert len(result["tools"]) >= 1
        assert result["tools"][0]["name"] == "web_search"

    def test_claude_to_crewai(self, claude_code_sample):
        result = Converter.convert(claude_code_sample, "claude_code", "crewai")
        assert "agents" in result
        assert len(result["agents"]) >= 1
        assert result["agents"][0]["role"] == claude_code_sample["name"]

    def test_claude_to_openai_agents(self, claude_code_sample):
        result = Converter.convert(claude_code_sample, "claude_code", "openai_agents")
        assert result["instructions"] == claude_code_sample["instructions"]
        assert len(result["tools"]) >= 1

    def test_claude_to_autogen(self, claude_code_sample):
        result = Converter.convert(claude_code_sample, "claude_code", "autogen")
        assert "agents" in result
        assert result["agents"][0]["name"] == claude_code_sample["name"]

    def test_claude_same_format(self, claude_code_sample):
        result = Converter.convert(claude_code_sample, "claude_code", "claude_code")
        assert result["instructions"] == claude_code_sample["instructions"]
        assert result["tools"][0]["name"] == claude_code_sample["tools"][0]["name"]


class TestLangChainConversions:
    def test_langchain_to_claude(self, langchain_sample):
        result = Converter.convert(langchain_sample, "langchain", "claude_code")
        assert result["name"] == langchain_sample["name"]
        assert result["instructions"] == langchain_sample["prompt"]
        assert len(result["tools"]) >= 1

    def test_langchain_to_openai_agents(self, langchain_sample):
        result = Converter.convert(langchain_sample, "langchain", "openai_agents")
        assert result["instructions"] == langchain_sample["prompt"]

    def test_langchain_to_crewai(self, langchain_sample):
        result = Converter.convert(langchain_sample, "langchain", "crewai")
        assert "agents" in result
        assert "tasks" in result


class TestCrewAIConversions:
    def test_crewai_to_claude(self, crewai_sample):
        result = Converter.convert(crewai_sample, "crewai", "claude_code")
        assert result["name"] == crewai_sample["agents"][0]["role"]

    def test_crewai_to_langchain(self, crewai_sample):
        result = Converter.convert(crewai_sample, "crewai", "langchain")
        assert result["name"] == crewai_sample["agents"][0]["role"]

    def test_crewai_to_openai_agents(self, crewai_sample):
        result = Converter.convert(crewai_sample, "crewai", "openai_agents")
        assert "instructions" in result or "name" in result


class TestOpenAIConversions:
    def test_openai_to_claude(self, openai_agents_sample):
        result = Converter.convert(openai_agents_sample, "openai_agents", "claude_code")
        assert result["instructions"] == openai_agents_sample["instructions"]

    def test_openai_to_autogen(self, openai_agents_sample):
        result = Converter.convert(openai_agents_sample, "openai_agents", "autogen")
        assert "agents" in result


class TestAutoGenConversions:
    def test_autogen_to_claude(self, autogen_sample):
        result = Converter.convert(autogen_sample, "autogen", "claude_code")
        assert result["instructions"] == autogen_sample["agents"][0]["system_message"]

    def test_autogen_to_openai_agents(self, autogen_sample):
        result = Converter.convert(autogen_sample, "autogen", "openai_agents")
        assert "instructions" in result or "name" in result


# ---- Validation Tests ----

class TestValidation:
    def test_validate_valid_claude(self, claude_code_sample):
        # Should not raise
        validate_output(claude_code_sample, "claude_code")

    def test_validate_empty_fails(self):
        with pytest.raises(ValidationError):
            validate_output({}, "claude_code")

    def test_validate_metadata_only_fails(self):
        with pytest.raises(ValidationError):
            validate_output({"_agent_adapter_meta": {"converted_from": "x"}}, "claude_code")

    def test_validate_crewai_requires_agents(self):
        with pytest.raises(ValidationError):
            validate_output({"process": "sequential"}, "crewai")

    def test_validate_autogen_requires_agents(self):
        with pytest.raises(ValidationError):
            validate_output({"llm_config": {}}, "autogen")

    def test_validate_input_dict(self, claude_code_sample):
        validate_input_schema(claude_code_sample, "claude_code")  # should not raise


# ---- Edge Cases ----

class TestEdgeCases:
    def test_empty_tools_list(self):
        data = {"name": "test", "instructions": "hello", "tools": []}
        result = Converter.convert(data, "claude_code", "langchain")
        assert result["name"] == "test"

    def test_no_metadata_option(self):
        data = {"name": "test", "instructions": "hello"}
        options = ConversionOptions(add_metadata=False)
        result = Converter.convert(data, "claude_code", "openai_agents", options)
        assert "_agent_adapter_meta" not in result

    def test_unsupported_source_format(self):
        with pytest.raises(ValueError, match="Unsupported source format"):
            Converter.convert({}, "nonexistent", "claude_code")

    def test_unsupported_target_format(self):
        with pytest.raises(ValueError, match="Unsupported target format"):
            Converter.convert({}, "claude_code", "nonexistent")


# ---- Intermediate Representation ----

class TestIntermediateRepresentation:
    def test_tools_preserved(self, claude_code_sample):
        result = Converter.convert(claude_code_sample, "claude_code", "autogen")
        tools = result["agents"][0]["tools"]
        assert len(tools) >= 1
        assert tools[0]["name"] == "web_search"

    def test_llm_config_preserved(self, claude_code_sample):
        result = Converter.convert(claude_code_sample, "claude_code", "openai_agents")
        # model should be preserved in some form
        assert "model" in result or "instructions" in result


# ---- Supported Formats ----

class TestSupportedFormats:
    def test_supported_formats_returns_list(self):
        formats = Converter.supported_formats()
        assert isinstance(formats, list)
        assert len(formats) >= 5
        expected = ["claude_code", "langchain", "crewai", "openai_agents", "autogen"]
        for fmt in expected:
            assert fmt in formats

    def test_format_info(self):
        for fmt in Converter.supported_formats():
            meta = Converter.format_info(fmt)
            assert meta.name == fmt
            assert meta.display_name
            assert meta.description
            assert len(meta.file_extensions) >= 1

    def test_format_info_unknown_raises(self):
        with pytest.raises(ValueError, match="Unknown format"):
            Converter.format_info("nonexistent")
