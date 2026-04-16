# agent-adapter

**Convertidor de formatos de definición de IA Agent multi-framework**

Convierte definiciones de agentes de IA entre Claude Code, LangChain, CrewAI, OpenAI Agents SDK y AutoGen con un solo comando.

## Características

- **5 frameworks soportados**: Claude Code, LangChain, CrewAI, OpenAI Agents SDK, AutoGen
- **Detección automática**: Identifica automáticamente el formato de origen
- **CLI + Web UI**: Interfaz de línea de comandos o interfaz web local
- **Procesamiento por lotes**: Convierte directorios completos
- **Validación de Schema**: Garantiza la corrección del formato de salida
- **Sin dependencias externas** (core): Solo stdlib de Python + Pydantic

## Instalación

\`\`\`bash
pip install agent-adapter
\`\`\`

Con interfaz web:

\`\`\`bash
pip install "agent-adapter[web]"
\`\`\`

## Inicio rápido

\`\`\`bash
# Detección automática y conversión
agent-adapter convert input.json output.yaml

# Conversión con formato específico
agent-adapter convert input.yaml output.json --from langchain --to claude_code

# Lote: convertir directorio entero
agent-adapter batch ./agents/ ./converted/ --to claude_code

# Detectar formato
agent-adapter detect input.json

# Ver todos los formatos soportados
agent-adapter info
\`\`\`

## Formatos soportados

| Formato | Nombre CLI | Descripción |
|---------|------------|-------------|
| Claude Code | claude_code | Definición de proyecto Claude Code |
| LangChain | langchain | Definición de Agent y Chain de LangChain |
| CrewAI | crewai | Definición de equipo y Agent de CrewAI |
| OpenAI Agents SDK | openai_agents | Formato de OpenAI Agents SDK |
| AutoGen | autogen | Configuración multi-agente de Microsoft AutoGen |

## Requisitos

- Python 3.10+

## Licencia

MIT
