# agent-adapter

**多框架 AI Agent 定义格式转换器**

在不同 AI Agent 框架之间无缝迁移定义：Claude Code、LangChain、CrewAI、OpenAI Agents SDK、AutoGen，一条命令搞定。

## 核心特性

- **支持 5 大框架**：Claude Code、LangChain、CrewAI、OpenAI Agents SDK、AutoGen
- **智能格式检测**：自动识别源文件格式，无需手动指定
- **CLI + Web 双界面**：命令行高效操作，也可启动本地 Web 可视化界面
- **批量转换**：整目录批量处理，支持 glob 模式匹配
- **Schema 校验**：内置校验确保输出格式正确
- **零外部依赖**（核心包）：仅依赖 Python 标准库 + Pydantic

## 安装

\`\`\`bash
pip install agent-adapter
\`\`\`

启用 Web 界面：

\`\`\`bash
pip install "agent-adapter[web]"
\`\`\`

开发安装：

\`\`\`bash
git clone https://github.com/gitstq/agent-adapter
cd agent-adapter
pip install -e ".[dev]"
\`\`\`

## 快速开始

### 命令行

\`\`\`bash
# 自动检测格式并转换
agent-adapter convert input.json output.yaml

# 显式指定源格式和目标格式
agent-adapter convert input.yaml output.json --from langchain --to claude_code

# 批量转换整个目录
agent-adapter batch ./agents/ ./converted/ --to claude_code

# 检测文件格式
agent-adapter detect input.json

# 查看支持的所有格式
agent-adapter info
\`\`\`

### Web 界面

\`\`\`bash
agent-adapter-web
# 然后在浏览器打开 http://localhost:8000
\`\`\`

### Python API

\`\`\`python
from agent_adapter.core.converter import Converter

# 在格式之间转换
result = Converter.convert(
    source_data,
    source_format="langchain",
    target_format="claude_code",
)

# 转换文件
Converter.convert_file("input.yaml", "output.json", target_format="crewai")
\`\`\`

## 支持的格式

| 格式 | CLI 名称 | 说明 |
|------|----------|------|
| Claude Code | claude_code | Claude Code 项目定义 |
| LangChain | langchain | LangChain Agent 和 Chain 定义 |
| CrewAI | crewai | CrewAI 团队和 Agent 定义 |
| OpenAI Agents SDK | openai_agents | OpenAI Agents SDK 格式 |
| AutoGen | autogen | Microsoft AutoGen 多智能体配置 |

## 设计思路与迭代规划

### 核心设计

`agent-adapter` 采用中间表示层（Intermediate Representation）架构：

1. **格式解析器（Normalize）**：将源格式解析为框架无关的中间数据结构
2. **中间表示层**：统一描述 Agent 的名称、指令、工具、记忆等核心要素
3. **格式生成器（from_intermediate）**：将中间表示转换为目标框架格式

### 迭代路线图

- [x] v1.0: 核心 5 框架转换（Claude Code、LangChain、CrewAI、OpenAI Agents SDK、AutoGen）
- [ ] v1.1: MCP（Model Context Protocol）格式支持
- [ ] v1.2: Semantic Kernel 格式支持
- [ ] v2.0: Agent Workflow 迁移（不只是单个 Agent，还支持整个工作流迁移）
- [ ] v2.1: VS Code 插件集成

## 项目结构

\`\`\`
agent_adapter/
├── cli.py              # Click CLI 入口
├── core/
│   ├── converter.py    # 核心转换引擎
│   ├── validators.py   # Schema 校验
│   └── diff_viewer.py  # ANSI 彩色 diff 展示
├── formats/
│   ├── base.py         # 基类
│   ├── claude_code.py
│   ├── langchain.py
│   ├── crewai.py
│   ├── openai_agents.py
│   └── autogen.py
└── web/
    └── server.py       # FastAPI Web UI
\`\`\`

## 环境要求

- Python 3.10+
- 推荐使用 pip/pipx 安装

在中国大陆网络环境下，推荐使用镜像源安装：

\`\`\`bash
pip install agent-adapter -i https://pypi.tuna.tsinghua.edu.cn/simple
\`\`\`

## 开源协议

MIT License
