"""ANSI-colored diff viewer using Rich."""

from __future__ import annotations

import json
import difflib
from typing import Any

try:
    from rich.console import Console
    from rich.syntax import Syntax
    from rich.table import Table
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


def render_diff(
    original: dict[str, Any],
    converted: dict[str, Any],
    original_format: str,
    target_format: str,
    use_color: bool = True,
) -> str:
    """Render a side-by-side diff between original and converted data."""

    orig_str = json.dumps(original, ensure_ascii=False, indent=2)
    conv_str = json.dumps(converted, ensure_ascii=False, indent=2)

    # Compute line-by-line diff
    orig_lines = orig_str.splitlines(keepends=True)
    conv_lines = conv_str.splitlines(keepends=True)

    diff_lines = list(difflib.unified_diff(
        orig_lines, conv_lines,
        fromfile=f"Original ({original_format})",
        tofile=f"Converted ({target_format})",
        lineterm="",
        n=3,
    ))

    if not diff_lines:
        return "  (no differences — content is identical)"

    result_lines = []
    for line in diff_lines:
        if use_color:
            if line.startswith("+++") or line.startswith("---") or line.startswith("@@"):
                # Header lines
                result_lines.append(f"[dim]{line}[/dim]")
            elif line.startswith("+"):
                result_lines.append(f"[green]{line}[/green]")
            elif line.startswith("-"):
                result_lines.append(f"[red]{line}[/red]")
            else:
                result_lines.append(line)
        else:
            result_lines.append(line)

    return "".join(result_lines)


def render_table(
    data: dict[str, Any],
    title: str = "Agent Definition",
    format_name: str = "unknown",
) -> str:
    """Render agent data as a rich table."""
    if not RICH_AVAILABLE:
        return json.dumps(data, ensure_ascii=False, indent=2)

    console = Console(force_terminal=True, encoding="utf-8")
    table = Table(title=f"{title} [{format_name}]", show_header=True, header_style="bold cyan")

    table.add_column("Field", style="bold", width=25)
    table.add_column("Value", style="")

    def format_value(v: Any, depth: int = 0) -> str:
        if isinstance(v, dict):
            lines = []
            for k2, v2 in v.items():
                indent = "  " * (depth + 1)
                lines.append(f"{indent}{k2}: {format_value(v2, depth+1)}")
            return "\n".join(lines) if lines else "{}"
        elif isinstance(v, list):
            if len(v) == 0:
                return "[]"
            return f"[{len(v)} items]"
        elif isinstance(v, str) and len(v) > 100:
            return v[:97] + "..."
        else:
            return str(v)

    for key, value in data.items():
        if key.startswith("_agent_adapter"):
            continue
        table.add_row(key, format_value(value))

    import io
    buffer = io.StringIO()
    temp_console = Console(file=buffer, force_terminal=True)
    temp_console.print(table)
    return buffer.getvalue()


def print_preview(data: dict[str, Any], format_name: str) -> None:
    """Print a formatted preview of agent data."""
    if RICH_AVAILABLE:
        from rich.console import Console
        from rich.syntax import Syntax

        console = Console()
        json_str = json.dumps(data, ensure_ascii=False, indent=2)
        syntax = Syntax(json_str, "json", theme="monokai", line_numbers=True)
        console.print(f"\n[bold cyan][FILE] {format_name.upper()} Preview[/bold cyan]")
        console.print(syntax)
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2))
