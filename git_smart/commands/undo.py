"""git-smart undo: Safely undo git operations."""

import subprocess
import click
from rich.console import Console
from rich.prompt import Confirm
from rich.panel import Panel

console = Console()


def _run_git(cmd: list[str], check: bool = True) -> str:
    result = subprocess.run(["git"] + cmd, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise click.ClickException(result.stderr.strip())
    return result.stdout.strip()


def _show_reflog(n: int = 5):
    """Show recent git operations."""
    log = _run_git(["reflog", f"-{n}", "--format=%h %gd: %s (%ar)"])
    return log


@click.command()
@click.option("--soft", "mode", flag_value="soft", help="Undo commit but keep changes staged")
@click.option("--mixed", "mode", flag_value="mixed", help="Undo commit and unstage changes (default)")
@click.option("--hard", "mode", flag_value="hard", help="Undo commit and discard changes (DANGEROUS)")
@click.option("-n", "--steps", default=1, help="Number of commits to undo (default: 1)")
@click.option("--staged", "undo_staged", is_flag=True, help="Unstage files (git reset HEAD)")
@click.option("--file", "undo_file", help="Undo changes to a specific file")
@click.option("--merge", "abort_merge", is_flag=True, help="Abort a merge in progress")
@click.option("--rebase", "abort_rebase", is_flag=True, help="Abort a rebase in progress")
def undo(mode, steps, undo_staged, undo_file, abort_merge, abort_rebase):
    """Undo git operations safely.

    Supports:
    - Undoing commits (soft/mixed/hard reset)
    - Unstaging files
    - Discarding file changes
    - Aborting merges and rebases
    """
    # Special operations
    if abort_merge:
        _run_git(["merge", "--abort"])
        console.print("[green]✅ Merge aborted.[/green]")
        return

    if abort_rebase:
        _run_git(["rebase", "--abort"])
        console.print("[green]✅ Rebase aborted.[/green]")
        return

    if undo_staged:
        _run_git(["reset", "HEAD"])
        console.print("[green]✅ All files unstaged.[/green]")
        return

    if undo_file:
        result = subprocess.run(
            ["git", "checkout", "--", undo_file],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            console.print(f"[green]✅ Reverted changes to: {undo_file}[/green]")
        else:
            console.print(f"[red]Failed to revert: {undo_file}[/red]\n{result.stderr}")
        return

    # Undo commits
    if mode is None:
        mode = "mixed"  # default safe mode

    # Show what will be undone
    console.print(Panel.fit(
        f"[bold]About to undo {steps} commit(s)[/bold]\n"
        f"Mode: [yellow]{mode.upper()}[/yellow]",
        title="⚠️  Undo Confirmation"
    ))

    log = _run_git(["log", f"-{steps+1}", "--oneline", "--decorate"])
    lines = log.split("\n")
    for line in lines[:steps]:
        console.print(f"  [dim]→[/dim] [red]{line}[/red]")

    console.print(f"  [dim]→[/dim] [green]{lines[steps] if len(lines) > steps else 'HEAD'}[/green] [dim](after undo)[/dim]")

    # For hard reset, extra warning
    if mode == "hard":
        console.print("\n[bold red]🔥 HARD RESET: Uncommitted changes will be PERMANENTLY LOST![/bold red]")

    if not Confirm.ask(f"\nProceed with {mode} reset?", default=mode != "hard"):
        console.print("[dim]Cancelled.[/dim]")
        return

    _run_git(["reset", f"--{mode}", f"HEAD~{steps}"])
    console.print(f"[green]✅ Undid {steps} commit(s) with --{mode} reset.[/green]")

    if mode != "hard":
        console.print("[dim]Tip: Changes are preserved. Use `git-smart commit` to re-commit.[/dim]")
