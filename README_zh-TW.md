# agent-adapter

**多框架 AI Agent 定義格式轉換器**

在不同 AI Agent 框架之間無縫遷移定義：Claude Code、LangChain、CrewAI、OpenAI Agents SDK、AutoGen，一條指令搞定。

## 核心特性

- **支援 5 大框架**：Claude Code、LangChain、CrewAI、OpenAI Agents SDK、AutoGen
- **智慧格式偵測**：自動識別源檔案格式，無需手動指定
- **CLI + Web 雙界面**：命令列高效操作，也可啟動本地 Web 視覺化介面
- **批次轉換**：整目錄批次處理，支援 glob 模式匹配
- **Schema 驗證**：內建驗證確保輸出格式正確
- **零外部依賴**（核心包）：僅依賴 Python 標準庫 + Pydantic

## 安裝

\`\`\`bash
pip install agent-adapter
\`\`\`

## 快速開始

\`\`\`bash
# 自動偵測格式並轉換
agent-adapter convert input.json output.yaml

# 指定源格式和目標格式
agent-adapter convert input.yaml output.json --from langchain --to claude_code

# 批次轉換整個目錄
agent-adapter batch ./agents/ ./converted/ --to claude_code

# 偵測檔案格式
agent-adapter detect input.json
\`\`\`

## 支援的格式

| 格式 | CLI 名稱 | 說明 |
|------|----------|------|
| Claude Code | claude_code | Claude Code 專案定義 |
| LangChain | langchain | LangChain Agent 和 Chain 定義 |
| CrewAI | crewai | CrewAI 團隊和 Agent 定義 |
| OpenAI Agents SDK | openai_agents | OpenAI Agents SDK 格式 |
| AutoGen | autogen | Microsoft AutoGen 多智能體配置 |

## 環境需求

- Python 3.10+

## 開源協議

MIT License
