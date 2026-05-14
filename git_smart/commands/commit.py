"""git-smart commit: Interactive conventional commit helper."""

import subprocess
import sys
import click
from rich.console import Console
from rich.prompt import Prompt, Confirm

console = Console()

TYPES = {
    "feat": "A new feature",
    "fix": "A bug fix",
    "docs": "Documentation changes",
    "style": "Code style (formatting, missing semicolons, etc.)",
    "refactor": "Code refactoring (no feature change, no bug fix)",
    "perf": "Performance improvement",
    "test": "Adding or correcting tests",
    "chore": "Build process, dependencies, tooling",
    "ci": "CI/CD changes",
    "revert": "Revert a previous commit",
}


def _get_staged_diff() -> str:
    """Get the diff of staged changes."""
    return subprocess.check_output(
        ["git", "diff", "--cached"], text=True
    )


def _has_staged_changes() -> bool:
    return subprocess.run(
        ["git", "diff", "--cached", "--quiet"]
    ).returncode != 0


@click.command()
@click.option("-m", "--message", help="Commit message (bypasses interactive mode)")
@click.option("-t", "--type", "commit_type", help="Conventional commit type")
@click.option("-s", "--scope", help="Commit scope (e.g., 'cli', 'api')")
@click.option("--breaking", is_flag=True, help="Mark as BREAKING CHANGE")
@click.option("--amend", is_flag=True, help="Amend the previous commit")
@click.option("--no-verify", is_flag=True, help="Skip pre-commit hooks")
def commit(message, commit_type, scope, breaking, amend, no_verify):
    """Create a well-formatted conventional commit.

    Interactive mode guides you through the Conventional Commits spec:
    https://www.conventionalcommits.org/
    """
    if not _has_staged_changes() and not amend:
        console.print("[yellow]⚠️  No staged changes. Stage files with `git add` first.[/yellow]")
        console.print("[dim]Tip: Use `git add -A` to stage everything, or `git add <file>` for specific files.[/dim]")
        raise SystemExit(1)

    if message:
        # Non-interactive mode
        if commit_type:
            prefix = commit_type
            if scope:
                prefix += f"({scope})"
            if breaking:
                prefix += "!"
            message = f"{prefix}: {message}"
        subprocess.run(["git", "commit", "-m", message] +
                       (["--amend"] if amend else []) +
                       (["--no-verify"] if no_verify else []))
        console.print(f"[green]✅ Committed:[/green] {message}")
        return

    # Interactive mode
    console.print("\n[bold]📝 Conventional Commit Builder[/bold]\n")

    # Show staged summary
    staged_files = subprocess.check_output(
        ["git", "diff", "--cached", "--name-only"], text=True
    ).strip()
    file_count = len(staged_files.split("\n")) if staged_files else 0
    console.print(f"[dim]Staged: {file_count} file(s)[/dim]\n")

    # Choose type
    console.print("[bold]Commit type:[/bold]")
    for i, (t, desc) in enumerate(TYPES.items(), 1):
        console.print(f"  [cyan]{i}.[/cyan] [bold]{t}[/bold] — {desc}")

    while True:
        choice = Prompt.ask("Choose type", default="1")
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(TYPES):
                commit_type = list(TYPES.keys())[idx]
                break
        except ValueError:
            if choice in TYPES:
                commit_type = choice
                break
        console.print("[red]Invalid choice. Enter a number (1-10) or type name.[/red]")

    # Scope (optional)
    scope = Prompt.ask("Scope (optional, press enter to skip)", default="").strip()

    # Breaking change
    breaking = Confirm.ask("Breaking change?", default=False)

    # Description
    description = Prompt.ask("Short description")

    # Body (optional)
    console.print("[dim]Body (optional — press Enter twice to finish):[/dim]")
    lines = []
    while True:
        line = Prompt.ask("", default="", show_default=False)
        if line == "":
            break
        lines.append(line)

    # Footer (optional)
    footer = Prompt.ask("Footer / issue refs (optional)", default="").strip()

    # Build commit message
    prefix = commit_type
    if scope:
        prefix += f"({scope})"
    if breaking:
        prefix += "!"

    full_message = f"{prefix}: {description}"
    if lines or breaking or footer:
        full_message += "\n"
        if lines:
            full_message += "\n" + "\n".join(lines)
        if breaking:
            full_message += "\n\nBREAKING CHANGE: " + description
        if footer:
            full_message += "\n\n" + footer

    console.print(f"\n[bold]Commit message:[/bold]")
    console.print(f"[cyan]{full_message}[/cyan]\n")

    if not Confirm.ask("Proceed with commit?", default=True):
        console.print("[dim]Cancelled.[/dim]")
        return

    cmd = ["git", "commit", "-m", full_message]
    if amend:
        cmd.append("--amend")
    if no_verify:
        cmd.append("--no-verify")

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        console.print(f"[green]✅ Committed successfully![/green]")
    else:
        console.print(f"[red]Commit failed:[/red]\n{result.stderr}")
