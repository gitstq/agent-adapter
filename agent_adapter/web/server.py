"""FastAPI web UI for agent-adapter."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Optional

try:
    from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Body
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

from agent_adapter.core.converter import Converter, ConversionOptions


app = FastAPI(
    title="agent-adapter",
    description="Multi-framework AI Agent definition format converter",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>agent-adapter Web UI</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; min-height: 100vh; padding: 2rem; }
  .container { max-width: 900px; margin: 0 auto; }
  h1 { color: #38bdf8; margin-bottom: 0.5rem; font-size: 1.8rem; }
  .subtitle { color: #94a3b8; margin-bottom: 2rem; font-size: 0.9rem; }
  .card { background: #1e293b; border-radius: 12px; padding: 1.5rem; margin-bottom: 1.5rem; border: 1px solid #334155; }
  .card h2 { color: #38bdf8; font-size: 1rem; margin-bottom: 1rem; text-transform: uppercase; letter-spacing: 0.05em; }
  label { display: block; color: #94a3b8; font-size: 0.85rem; margin-bottom: 0.5rem; }
  select, textarea, input[type=text] { width: 100%; padding: 0.75rem; background: #0f172a; border: 1px solid #334155; border-radius: 8px; color: #e2e8f0; font-size: 0.9rem; font-family: 'Consolas', monospace; }
  select:focus, textarea:focus, input:focus { outline: none; border-color: #38bdf8; }
  textarea { min-height: 300px; resize: vertical; }
  .formats-row { display: flex; gap: 1rem; margin-bottom: 1rem; }
  .formats-row select { flex: 1; }
  .arrow { color: #38bdf8; font-size: 1.5rem; align-self: center; padding-top: 1.5rem; }
  button { background: #0ea5e9; color: white; border: none; padding: 0.75rem 2rem; border-radius: 8px; font-size: 1rem; cursor: pointer; font-weight: 600; }
  button:hover { background: #0284c7; }
  button:disabled { background: #334155; cursor: not-allowed; }
  .result-card { background: #0f172a; border-radius: 8px; padding: 1rem; margin-top: 1rem; border: 1px solid #334155; }
  .result-card pre { white-space: pre-wrap; word-break: break-all; font-size: 0.85rem; max-height: 400px; overflow-y: auto; }
  .error { background: rgba(239,68,68,0.1); border-color: #ef4444; padding: 1rem; border-radius: 8px; color: #f87171; }
  .formats-info { display: flex; gap: 0.5rem; flex-wrap: wrap; }
  .format-tag { background: #334155; padding: 0.25rem 0.75rem; border-radius: 999px; font-size: 0.8rem; color: #38bdf8; }
</style>
</head>
<body>
<div class="container">
  <h1>🤖 agent-adapter</h1>
  <p class="subtitle">Multi-framework AI Agent definition format converter</p>

  <div class="card">
    <h2>📋 Supported Formats</h2>
    <div class="formats-info" id="formats"></div>
  </div>

  <div class="card">
    <h2>🔄 Convert Agent Definition</h2>
    <div class="formats-row">
      <div style="flex:1">
        <label>Source Format</label>
        <select id="source"><option value="auto">Auto-detect</option></select>
      </div>
      <div class="arrow">→</div>
      <div style="flex:1">
        <label>Target Format</label>
        <select id="target"></select>
      </div>
    </div>
    <div style="margin-bottom:1rem">
      <label>Or paste agent definition JSON/YAML:</label>
      <textarea id="input" placeholder='Paste your agent definition here (JSON or YAML), e.g.:\n\n{\n  "name": "my-agent",\n  "instructions": "You are a helpful assistant.",\n  "tools": [{"name": "search", "description": "Search the web"}]\n}'></textarea>
    </div>
    <button id="convert" onclick="doConvert()">Convert</button>
    <div id="result"></div>
  </div>
</div>

<script>
const FORMATS = [];
async function load() {
  const res = await fetch('/api/formats');
  const data = await res.json();
  FORMATS.push(...data.formats);
  const src = document.getElementById('source');
  const tgt = document.getElementById('target');
  const info = document.getElementById('formats');
  for (const f of data.formats) {
    const opt = document.createElement('option');
    opt.value = f; opt.text = f;
    tgt.appendChild(opt.cloneNode(true));
    const tag = document.createElement('span');
    tag.className = 'format-tag'; tag.textContent = f;
    info.appendChild(tag);
  }
  tgt.value = 'claude_code';
}
async function doConvert() {
  const btn = document.getElementById('convert');
  const result = document.getElementById('result');
  btn.disabled = true;
  result.innerHTML = '';
  try {
    const body = {
      data: document.getElementById('input').value,
      source_format: document.getElementById('source').value || 'auto',
      target_format: document.getElementById('target').value,
    };
    const res = await fetch('/api/convert', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(body),
    });
    const r = await res.json();
    if (r.error) {
      result.innerHTML = '<div class="error">Error: ' + r.error + '</div>';
    } else {
      result.innerHTML = '<div class="result-card"><pre>' + r.result + '</pre></div>';
    }
  } catch(e) {
    result.innerHTML = '<div class="error">' + e.message + '</div>';
  }
  btn.disabled = false;
}
load();
</script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_PAGE


@app.get("/api/formats")
async def get_formats():
    return JSONResponse({
        "formats": Converter.supported_formats(),
        "version": "1.0.0",
    })


@app.post("/api/convert")
async def api_convert(
    data: str = Body(...),
    source_format: str = Body("auto"),
    target_format: str = Body("claude_code"),
):
    if not FASTAPI_AVAILABLE:
        raise HTTPException(503, "Web dependencies not installed")

    # Parse input data
    import yaml
    try:
        parsed = json.loads(data)
    except json.JSONDecodeError:
        try:
            parsed = yaml.safe_load(data)
        except Exception:
            raise HTTPException(400, "Invalid JSON or YAML input")

    # Detect format
    if source_format == "auto":
        detected = Converter.detect_format(parsed)
        if detected == "unknown":
            raise HTTPException(400, "Cannot auto-detect format. Please specify --from.")
        source_format = detected

    # Convert
    try:
        options = ConversionOptions(add_metadata=True)
        result = Converter.convert(parsed, source_format, target_format, options)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, f"Conversion failed: {e}")

    return JSONResponse({
        "result": json.dumps(result, ensure_ascii=False, indent=2),
        "source_format": source_format,
        "target_format": target_format,
    })


def main():
    """Run the web server."""
    if not FASTAPI_AVAILABLE:
        print("ERROR: fastapi and uvicorn are required for web UI.")
        print("Install with: pip install agent-adapter[web]")
        import sys; sys.exit(1)

    print("Starting agent-adapter web UI at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()
