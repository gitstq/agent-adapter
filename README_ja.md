# agent-adapter

**マルチフレームワーク AI Agent 定義フォーマット変換ツール**

Claude Code、LangChain、CrewAI、OpenAI Agents SDK、AutoGen 間でAI Agent定義をシームレスに変換します。

## 特徴

- **5フレームワーク対応**：Claude Code、LangChain、CrewAI、OpenAI Agents SDK、AutoGen
- **自動フォーマット検出**：ファイル構造からソースフォーマットを自動識別
- **CLI + Web UI**：コマンドラインまたはローカルWebインターフェース
- **バッチ処理**：ディレクトリ全体の批量変換
- **Schema検証**：出力フォーマットの正確性を保証

## インストール

\`\`\`bash
pip install agent-adapter
\`\`\`

Web UI付きインストール：

\`\`\`bash
pip install "agent-adapter[web]"
\`\`\`

## クイックスタート

\`\`\`bash
# 自動検出と変換
agent-adapter convert input.json output.yaml

# フォーマット指定変換
agent-adapter convert input.yaml output.json --from langchain --to claude_code

# バッチ変換
agent-adapter batch ./agents/ ./converted/ --to claude_code

# フォーマット検出
agent-adapter detect input.json

# 対応フォーマット一覧
agent-adapter info
\`\`\`

## 対応フォーマット

| フォーマット | CLI名 | 説明 |
|-------------|-------|------|
| Claude Code | claude_code | Claude Codeプロジェクト定義 |
| LangChain | langchain | LangChain Agent/Chain定義 |
| CrewAI | crewai | CrewAIチーム/Agent定義 |
| OpenAI Agents SDK | openai_agents | OpenAI Agents SDK形式 |
| AutoGen | autogen | Microsoft AutoGen設定 |

## 動作環境

- Python 3.10以上

## ライセンス

MIT License
