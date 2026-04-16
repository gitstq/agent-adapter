"""Command-line interface for agent-adapter."""

from __future__ import annotations

import sys
import json
import click
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from agent_adapter.core.converter import Converter, ConversionOptions
from agent_adapter.core.diff_viewer import render_diff, print_preview
from agent_adapter.core.validators import validate_input_schema, ValidationError
from agent_adapter import __version__


console = Console(force_terminal=True)


def _banner() -> str:
    return f"""
[bold cyan]agent-adapter[/bold cyan] [dim]v{__version__}[/dim]
[dim]Multi-framework AI Agent definition format converter[/dim]
""".strip()


@click.group()
@click.version_option(version=__version__)
def main():
    """agent-adapter: Convert AI Agent definitions between frameworks."""
    pass


@main.command()
def info():
    """Show information about all supported formats."""
    rprint(_banner())
    console.print()

    table = Table(title="Supported Formats", show_header=True)
    table.add_column("Format", style="cyan bold")
    table.add_column("Display Name", style="green")
    table.add_column("Description", style="white")
    table.add_column("Extensions", style="dim")

    for fmt in Converter.supported_formats():
        meta = Converter.format_info(fmt)
        table.add_row(
            meta.name,
            meta.display_name,
            meta.description,
            ", ".join(meta.file_extensions),
        )

    console.print(table)
    console.print()
    console.print("[dim]Use [bold]agent-adapter convert --help[/bold] for conversion options[/dim]")


@main.command()
@click.argument("input", type=click.Path(exists=True))
@click.argument("output", type=click.Path())
@click.option("--from", "source_format", type=str, default=None,
              help="Source format (auto-detected if omitted)")
@click.option("--to", "target_format", type=str, default="claude_code",
              help="Target format")
@click.option("--no-metadata", is_flag=True, help="Don't add conversion metadata")
@click.option("--diff", is_flag=True, help="Show diff before writing")
@click.option("--validate", is_flag=True, default=True, help="Validate output")
def convert(input, output, source_format, target_format, no_metadata, diff, validate):
    """Convert an agent definition file from one format to another."""
    rprint(_banner())
    console.print()

    input_path = Path(input)
    output_path = Path(output)

    try:
        # Load and detect
        data, detected = Converter.detect_format_from_file(input_path)
        source = source_format or detected

        if source == "unknown":
            console.print(
                "[yellow]! Could not auto-detect source format.[/yellow]\n"
                f"[dim]Detected data keys: {', '.join(list(data.keys())[:10])}[/dim]\n"
                "[dim]Please specify --from explicitly.[/dim]"
            )
            return

        console.print(f"[green]OK[/green] Source:   [bold]{source}[/bold] (auto-detected: {detected})")
        console.print(f"[green]OK[/green] Target:   [bold]{target_format}[/bold]")
        console.print()

        if validate:
            try:
                validate_input_schema(data, source)
            except ValidationError as e:
                console.print(f"[yellow]! Validation warning: {e}[/yellow]\n")

        # Convert
        options = ConversionOptions(add_metadata=not no_metadata)
        result = Converter.convert(data, source, target_format, options)

        # Show diff
        if diff:
            diff_text = render_diff(data, result, source, target_format)
            console.print(Panel(
                diff_text.strip(),
                title="[bold]Diff Preview[/bold]",
                border_style="cyan",
                expand=False,
            ))
            console.print()

        # Show preview
        print_preview(result, target_format)
        console.print()

        # Write
        output_path.parent.mkdir(parents=True, exist_ok=True)
        Converter.convert_file(input_path, output_path, source, target_format, options)
        console.print(f"[green]OK[/green] Written:  [bold]{output_path}[/bold]")

    except FileNotFoundError:
        console.print(f"[red]X File not found: {input}[/red]")
        sys.exit(1)
    except ValueError as e:
        console.print(f"[red]X Error: {e}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]X Unexpected error: {e}[/red]")
        if "--debug" in sys.argv:
            raise
        sys.exit(1)


@main.command()
@click.argument("input", type=click.Path(exists=True))
@click.option("--from", "source_format", type=str, default=None)
def detect(input, source_format):
    """Detect and display the format of an agent definition file."""
    data, detected = Converter.detect_format_from_file(input)
    meta = Converter.format_info(detected) if detected != "unknown" else None

    console.print(f"[bold]File:[/bold] {input}")
    console.print(f"[bold]Detected format:[/bold] [cyan]{detected}[/cyan]")

    if meta:
        console.print(f"[bold]Display name:[/bold] {meta.display_name}")
        console.print(f"[bold]Description:[/bold] {meta.description}")
        console.print(f"[bold]Website:[/bold] {meta.website_url or 'N/A'}")

    console.print(f"[bold]Top-level keys:[/bold]")
    for key in list(data.keys())[:20]:
        console.print(f"  - {key}")


@main.command()
@click.argument("input_dir", type=click.Path(exists=True))
@click.argument("output_dir", type=click.Path())
@click.option("--from", "source_format", type=str, default=None)
@click.option("--to", "target_format", type=str, default="claude_code")
@click.option("--pattern", type=str, default="*.json", help="Glob pattern for files")
def batch(input_dir, output_dir, source_format, target_format, pattern):
    """Batch convert all matching files in a directory."""
    console.print(f"[bold]Batch converting:[/bold] {input_dir} -> {output_dir}")
    console.print(f"[dim]Pattern: {pattern} | Format: {source_format or 'auto'} -> {target_format}[/dim]\n")

    results = Converter.convert_directory(
        input_dir, output_dir,
        source_format, target_format, pattern,
    )

    success = [k for k, v in results.items() if v == "success"]
    errors = [k for k, v in results.items() if v != "success"]

    table = Table(title=f"Results: {len(success)} success, {len(errors)} errors")
    table.add_column("Status", style="green")
    table.add_column("File", style="")

    for path, status in results.items():
        icon = "[green]OK[/green]" if status == "success" else f"[red]X {status}[/red]"
        table.add_row(icon, Path(path).name)

    console.print(table)


# Web server entry
def _web_main():
    """Launch the optional web UI."""
    try:
        from agent_adapter.web.server import main as web_main
        web_main()
    except ImportError:
        console.print("[red]Web UI requires optional dependencies.[/red]")
        console.print("[dim]Install with: pip install agent-adapter[web][/dim]")
        sys.exit(1)


if __name__ == "__main__":
    main()
