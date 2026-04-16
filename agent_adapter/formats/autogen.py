"""Claude Code format converter."""

from agent_adapter.formats.base import (
    BaseAgentFormat, FormatMetadata, IntermediateAgent,
    ToolDefinition, MemoryDefinition
)
from typing import Any


class ClaudeCodeFormat(BaseAgentFormat):

    def metadata(self) -> FormatMetadata:
        return FormatMetadata(
            name="claude_code",
            display_name="Claude Code",
            description="Claude Code project definition (CLAUDE.md, .claude/, .mcp.json)",
            file_extensions=[".md", ".json", ".yaml", ".yml"],
            website_url="https://docs.anthropic.com/en/docs/claude-code",
        )

    def normalize(self, raw: dict[str, Any]) -> IntermediateAgent:
        # Remove metadata added by agent-adapter
        raw = {k: v for k, v in raw.items() if not k.startswith("_agent_adapter")}

        name = raw.get("name", raw.get("project_name", "claude-agent"))
        description = raw.get("description", "")
        instructions = raw.get("instructions", "")

        # Extract tools
        tools = []
        raw_tools = raw.get("tools", [])
        for t in raw_tools:
            tools.append(ToolDefinition(
                name=t.get("name", ""),
                description=t.get("description", ""),
                parameters=t.get("parameters", {}),
                type="function",
            ))

        # Extract memory
        memory_config = raw.get("memory", {})
        memory = None
        if memory_config:
            memory = MemoryDefinition(
                type=memory_config.get("type", "buffer"),
                config=memory_config.get("config", {}),
            )

        # LLM config
        llm_config = raw.get("llm_config", {})

        return IntermediateAgent(
            name=name,
            description=description,
            instructions=instructions,
            tools=tools,
            memory=memory,
            llm_config=llm_config,
            metadata=raw.get("metadata", {}),
        )

    def from_intermediate(self, ia: IntermediateAgent) -> dict[str, Any]:
        result: dict[str, Any] = {}

        if ia.name and ia.name != "claude-agent":
            result["name"] = ia.name
        if ia.description:
            result["description"] = ia.description
        if ia.instructions:
            result["instructions"] = ia.instructions

        if ia.tools:
            result["tools"] = [
                {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                    "type": t.type,
                }
                for t in ia.tools
            ]

        if ia.memory:
            result["memory"] = {
                "type": ia.memory.type,
                "config": ia.memory.config,
            }

        if ia.llm_config:
            result["llm_config"] = ia.llm_config

        if ia.metadata:
            result["metadata"] = ia.metadata

        return result


"""LangChain format converter."""

from agent_adapter.formats.base import (
    BaseAgentFormat, FormatMetadata, IntermediateAgent,
    ToolDefinition, MemoryDefinition
)
from typing import Any


class LangChainFormat(BaseAgentFormat):

    def metadata(self) -> FormatMetadata:
        return FormatMetadata(
            name="langchain",
            display_name="LangChain",
            description="LangChain agent and chain definition",
            file_extensions=[".yaml", ".yml", ".json"],
            website_url="https://www.langchain.com",
        )

    def normalize(self, raw: dict[str, Any]) -> IntermediateAgent:
        raw = {k: v for k, v in raw.items() if not k.startswith("_agent_adapter")}

        name = raw.get("name", raw.get("agent_name", "langchain-agent"))
        description = raw.get("description", "")
        instructions = raw.get("prompt", raw.get("system_prompt", ""))

        tools = []
        raw_tools = raw.get("tools", [])
        for t in raw_tools:
            if isinstance(t, dict):
                tools.append(ToolDefinition(
                    name=t.get("name", ""),
                    description=t.get("description", ""),
                    parameters=t.get("parameters", t.get("args_schema", {})),
                    type="function",
                ))

        memory_config = raw.get("memory", {})
        memory = None
        if memory_config:
            memory = MemoryDefinition(
                type=memory_config.get("type", "buffer"),
                config=memory_config,
            )

        llm_config = raw.get("llm", raw.get("llm_config", {}))

        return IntermediateAgent(
            name=name,
            description=description,
            instructions=instructions,
            tools=tools,
            memory=memory,
            llm_config=llm_config,
        )

    def from_intermediate(self, ia: IntermediateAgent) -> dict[str, Any]:
        result: dict[str, Any] = {
            "name": ia.name,
            "description": ia.description,
        }

        if ia.instructions:
            result["prompt"] = ia.instructions
            result["system_prompt"] = ia.instructions

        if ia.tools:
            result["tools"] = [
                {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                }
                for t in ia.tools
            ]

        if ia.memory:
            result["memory"] = {
                "type": ia.memory.type,
                **ia.memory.config,
            }

        if ia.llm_config:
            result["llm_config"] = ia.llm_config

        return result


"""CrewAI format converter."""

from agent_adapter.formats.base import (
    BaseAgentFormat, FormatMetadata, IntermediateAgent,
    ToolDefinition, MemoryDefinition
)
from typing import Any


class CrewAIFormat(BaseAgentFormat):

    def metadata(self) -> FormatMetadata:
        return FormatMetadata(
            name="crewai",
            display_name="CrewAI",
            description="CrewAI crew and agent definition with tasks",
            file_extensions=[".yaml", ".yml", ".json"],
            website_url="https://www.crewai.com",
        )

    def normalize(self, raw: dict[str, Any]) -> IntermediateAgent:
        raw = {k: v for k, v in raw.items() if not k.startswith("_agent_adapter")}

        # CrewAI has multiple agents; we normalize the first one
        agents = raw.get("agents", [])
        agent = agents[0] if agents else {}

        name = agent.get("role", raw.get("name", "crewai-agent"))
        description = agent.get("backstory", agent.get("description", ""))
        instructions = agent.get("goal", agent.get("instructions", ""))

        tools = []
        raw_tools = agent.get("tools", [])
        for t in raw_tools:
            if isinstance(t, dict):
                tools.append(ToolDefinition(
                    name=t.get("name", ""),
                    description=t.get("description", ""),
                    parameters=t.get("parameters", {}),
                    type="function",
                ))

        # Tasks context
        tasks = raw.get("tasks", [])
        task_summary = "\n".join(
            f"- {t.get('description', '')}" for t in tasks
        ) if tasks else ""

        return IntermediateAgent(
            name=name,
            description=description,
            instructions=instructions,
            tools=tools,
            metadata={"tasks": tasks, "process": raw.get("process", "sequential")},
        )

    def from_intermediate(self, ia: IntermediateAgent) -> dict[str, Any]:
        return {
            "agents": [
                {
                    "role": ia.name,
                    "description": ia.description,
                    "backstory": ia.description,
                    "goal": ia.instructions,
                    "tools": [
                        {
                            "name": t.name,
                            "description": t.description,
                            "parameters": t.parameters,
                        }
                        for t in ia.tools
                    ] if ia.tools else [],
                }
            ],
            "tasks": [
                {
                    "description": ia.instructions or ia.description,
                    "agent": ia.name,
                }
            ],
            "process": ia.metadata.get("process", "sequential"),
        }


"""OpenAI Agents SDK format converter."""

from agent_adapter.formats.base import (
    BaseAgentFormat, FormatMetadata, IntermediateAgent,
    ToolDefinition, MemoryDefinition
)
from typing import Any


class OpenAIAgentsFormat(BaseAgentFormat):

    def metadata(self) -> FormatMetadata:
        return FormatMetadata(
            name="openai_agents",
            display_name="OpenAI Agents SDK",
            description="OpenAI Agents SDK agent definition",
            file_extensions=[".json", ".yaml", ".yml"],
            website_url="https://platform.openai.com/docs/agents",
        )

    def normalize(self, raw: dict[str, Any]) -> IntermediateAgent:
        raw = {k: v for k, v in raw.items() if not k.startswith("_agent_adapter")}

        name = raw.get("name", raw.get("id", "openai-agent"))
        instructions = raw.get("instructions", "")
        description = raw.get("description", "")

        tools = []
        for t in raw.get("tools", []):
            if isinstance(t, dict):
                tools.append(ToolDefinition(
                    name=t.get("name", ""),
                    description=t.get("description", ""),
                    parameters=t.get("parameters", {}),
                    type=t.get("type", "function"),
                ))

        return IntermediateAgent(
            name=name,
            description=description,
            instructions=instructions,
            tools=tools,
            llm_config=raw.get("model", {}),
        )

    def from_intermediate(self, ia: IntermediateAgent) -> dict[str, Any]:
        result: dict[str, Any] = {}

        if ia.name:
            result["name"] = ia.name
        if ia.description:
            result["description"] = ia.description
        if ia.instructions:
            result["instructions"] = ia.instructions

        if ia.tools:
            result["tools"] = [
                {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                    "type": t.type,
                }
                for t in ia.tools
            ]

        if ia.llm_config:
            result["model"] = ia.llm_config

        return result


"""AutoGen format converter."""

from agent_adapter.formats.base import (
    BaseAgentFormat, FormatMetadata, IntermediateAgent,
    ToolDefinition, MemoryDefinition
)
from typing import Any


class AutoGenFormat(BaseAgentFormat):

    def metadata(self) -> FormatMetadata:
        return FormatMetadata(
            name="autogen",
            display_name="AutoGen",
            description="Microsoft AutoGen multi-agent configuration",
            file_extensions=[".json", ".yaml", ".yml", ".py"],
            website_url="https://microsoft.github.io/autogen",
        )

    def normalize(self, raw: dict[str, Any]) -> IntermediateAgent:
        raw = {k: v for k, v in raw.items() if not k.startswith("_agent_adapter")}

        # Normalize from agent or first agent entry
        agents = raw.get("agents", [])
        agent = agents[0] if agents else raw

        name = agent.get("name", raw.get("name", "autogen-agent"))
        description = agent.get("description", "")
        instructions = agent.get("system_message", description)  # AutoGen uses system_message as instructions

        tools = []
        for t in agent.get("tools", raw.get("tools", [])):
            if isinstance(t, dict):
                tools.append(ToolDefinition(
                    name=t.get("name", ""),
                    description=t.get("description", ""),
                    parameters=t.get("parameters", {}),
                    type="function",
                ))

        return IntermediateAgent(
            name=name,
            description=description,
            instructions=instructions,
            tools=tools,
            llm_config=raw.get("llm_config", raw.get("config_list", {})),
        )

    def from_intermediate(self, ia: IntermediateAgent) -> dict[str, Any]:
        return {
            "agents": [
                {
                    "name": ia.name,
                    "description": ia.description,
                    "system_message": ia.instructions or ia.description,
                    "tools": [
                        {
                            "name": t.name,
                            "description": t.description,
                            "parameters": t.parameters,
                        }
                        for t in ia.tools
                    ] if ia.tools else [],
                }
            ],
            "llm_config": ia.llm_config,
        }
