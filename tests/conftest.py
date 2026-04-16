"""Pytest configuration and shared fixtures."""

import pytest


@pytest.fixture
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
                    "properties": {"query": {"type": "string", "description": "The search query"}},
                    "required": ["query"]
                },
                "type": "function"
            }
        ],
        "llm_config": {"model": "claude-sonnet-4-20250514", "temperature": 0.3}
    }


@pytest.fixture
def langchain_sample():
    return {
        "name": "langchain-agent",
        "description": "LangChain-based research agent",
        "prompt": "You are a research assistant. Use tools to find and cite information.",
        "tools": [{"name": "web_search", "description": "Search the web", "parameters": {"type": "object", "properties": {}}}],
        "llm": {"provider": "openai", "model": "gpt-4"}
    }


@pytest.fixture
def crewai_sample():
    return {
        "agents": [
            {
                "role": "researcher",
                "description": "A research specialist",
                "backstory": "PhD researcher with 10 years of experience.",
                "goal": "Find accurate information and cite sources.",
                "tools": [{"name": "web_search", "description": "Search the web", "parameters": {}}]
            }
        ],
        "tasks": [{"description": "Research the impact of AI on healthcare", "agent": "researcher"}],
        "process": "sequential"
    }


@pytest.fixture
def openai_agents_sample():
    return {
        "name": "openai-agent",
        "instructions": "You are a helpful assistant.",
        "description": "OpenAI Agents SDK agent",
        "tools": [{"name": "search", "description": "Web search", "parameters": {"type": "object", "properties": {"q": {"type": "string"}}}, "type": "function"}],
        "model": "gpt-4o"
    }


@pytest.fixture
def autogen_sample():
    return {
        "agents": [
            {
                "name": "assistant",
                "description": "A helpful AI assistant",
                "system_message": "You are a helpful assistant.",
                "tools": [{"name": "calculator", "description": "Perform calculations", "parameters": {}}]
            }
        ],
        "llm_config": {"model": "gpt-4", "temperature": 0.7}
    }
